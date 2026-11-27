"""일괄 등록의 JSONL 정합성·재실행·소유 범위 안의 최신 문서 교체를 검증한다."""

import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from uuid import UUID

from qdrant_client import QdrantClient, models

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"DATABASE_PASSWORD": "offline-bulk-key"}),
):
    from app.core.config import Settings
    from app.services import ManualInputError, ManualStorageError, SearchServiceError
    from app.services import bulk_manuals, indexing


class BulkManualTests(unittest.TestCase):
    """외부 DB·임베딩 없이 실제 Markdown·JSONL과 등록 SQL의 상태 변화를 확인한다."""

    def setUp(self) -> None:
        """임시 문서와 SQL 상태를 보관하는 DB 대역 및 벡터 저장소 대역을 준비한다."""
        self.temporary = tempfile.TemporaryDirectory(prefix="llmrag-bulk-test-")
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.config = Settings(
            _env_file=None, database_password="offline-bulk-key", qdrant_api_key=None,
            manuals_directory=str(self.directory / "canonical"),
        )
        self.documents: dict[UUID, tuple[str, bool]] = {}
        self.sources: dict[tuple[str, str], UUID] = {}
        self.chunks: dict[UUID, list[dict]] = {}
        self.index_state: tuple | None = None
        self.commits = 0
        self.snapshot: tuple = ()
        self.cursor_rows: list[tuple] = []
        self.connection = MagicMock()
        self.connection.__enter__.side_effect = self.enter_database
        self.connection.__exit__.side_effect = self.exit_database
        self.connection.execute.side_effect = self.execute
        cursor = self.connection.cursor.return_value.__enter__.return_value
        cursor.executemany.side_effect = self.insert_chunks
        cursor.execute.side_effect = self.execute_cursor
        cursor.fetchmany.side_effect = self.fetch_chunks
        self.enterContext(patch.object(bulk_manuals.psycopg, "connect", return_value=self.connection))
        self.client = MagicMock()
        self.client.delete.return_value.status = models.UpdateStatus.COMPLETED
        self.enterContext(patch.object(bulk_manuals, "QdrantClient", return_value=self.client))
        self.ensure = self.enterContext(patch.object(
            bulk_manuals, "ensure_index", return_value=("offline-active", []),
        ))
        self.ensure.side_effect = self.ensure_stub
        self.enterContext(patch.object(bulk_manuals.search_models, "count_embedding_tokens", side_effect=len))

    def enter_database(self) -> MagicMock:
        """트랜잭션 시작 상태를 복사하여 색인 실패 시 커밋 전 상태로만 되돌린다."""
        self.snapshot = copy.deepcopy((self.documents, self.sources, self.chunks, self.index_state))
        return self.connection

    def exit_database(self, exception_type: type | None, exception: Exception | None, traceback: object) -> bool:
        """정상 종료만 커밋하고 실패한 트랜잭션의 변경은 복구한다."""
        if exception_type is None:
            self.commits += 1
        else:
            self.documents, self.sources, self.chunks, self.index_state = self.snapshot
        return False

    def ensure_stub(self, client: QdrantClient, **kwargs: object) -> tuple[str, list[str]]:
        """기본 테스트에서는 현재 DB 문서 목록을 색인 상태 대신 반환한다."""
        return "offline-active", [str(manual_id) for manual_id in self.documents]

    def execute_cursor(self, sql: str) -> None:
        """실제 색인 복구가 요청한 정규 청크를 SQL 순서대로 준비한다."""
        self.assertTrue(sql.startswith("SELECT chunk_id, manual_id, chunk_index, payload"))
        self.cursor_rows = [
            (UUID(chunk["chunk_id"]), manual_id, chunk["chunk_index"], chunk)
            for manual_id in sorted(self.chunks) for chunk in self.chunks[manual_id]
        ]

    def fetch_chunks(self, size: int) -> list[tuple]:
        """준비한 정규 청크를 실제 배치 크기로 소비한다."""
        rows, self.cursor_rows = self.cursor_rows[:size], self.cursor_rows[size:]
        return rows

    def execute(self, sql: str, parameters: tuple = ()) -> MagicMock:
        """등록·연결·삭제 쿼리를 작은 상태 저장소에 적용하여 반복 등록 결과를 비교한다."""
        rows = []
        if sql.startswith("SELECT set_config") or sql.startswith("SELECT pg_advisory_xact_lock"):
            pass
        elif sql.startswith("SELECT signature, active_collection, checked_at"):
            rows = [self.index_state] if self.index_state else []
        elif sql.startswith("SELECT manual_id, title, source_filename, document_hash"):
            rows = [(manual_id, "Offline manual", "offline.md", value[0]) for manual_id, value in self.documents.items()]
        elif sql.startswith("INSERT INTO manual_index_state"):
            self.index_state = parameters[1:]
        elif sql.startswith("UPDATE manual_index_state"):
            if self.index_state:
                self.index_state = (*self.index_state[:2], datetime.now(timezone.utc) - timedelta(seconds=parameters[0]))
        elif sql.startswith("SELECT document_hash, manual_id"):
            rows = [(value[0], key) for key, value in self.documents.items()]
        elif sql.startswith("SELECT family_key, manual_id"):
            rows = [(family, manual_id) for (root, family), manual_id in self.sources.items() if root == parameters[0]]
        elif sql.startswith("INSERT INTO manual_documents"):
            manual_id, _, _, _, document_hash = parameters
            self.documents[manual_id] = (document_hash, True)
        elif sql.startswith("INSERT INTO manual_import_sources"):
            root, family, manual_id = parameters
            self.sources[root, family] = manual_id
        elif sql.startswith("SELECT manual_id FROM manual_documents AS documents"):
            rows = [
                (manual_id,) for manual_id in parameters[0]
                if self.documents[manual_id][1] and manual_id not in self.sources.values()
            ]
        elif sql.startswith("SELECT chunk_id FROM manual_chunks"):
            rows = [(UUID(chunk["chunk_id"]),) for manual_id in parameters[0] for chunk in self.chunks[manual_id]]
        elif sql.startswith("DELETE FROM manual_documents"):
            for manual_id in parameters[0]:
                del self.documents[manual_id]
                del self.chunks[manual_id]
        elif sql.startswith("SELECT count(*) FROM manual_chunks"):
            rows = [(sum(len(chunks) for chunks in self.chunks.values()),)]
        else:
            raise AssertionError(f"지원하지 않는 테스트 SQL: {sql}")
        result = MagicMock()
        result.fetchall.return_value = rows
        result.fetchone.return_value = rows[0] if rows else None
        return result

    def insert_chunks(self, sql: str, rows: list[tuple]) -> None:
        """실제로 읽어 들인 JSONL 페이로드를 문서 식별자별로 보관한다."""
        for _, manual_id, _, payload in rows:
            self.chunks.setdefault(manual_id, []).append(payload.obj)

    def prepare(self, filename: str, content: str) -> bulk_manuals.PreparedManual:
        """임시 Markdown을 작성하고 제품 코드와 같은 준비 경로로 JSONL을 생성한다."""
        path = self.directory / filename
        path.write_text(content, encoding="utf-8", newline="")
        return bulk_manuals.prepare_manual(path, path.with_suffix(".jsonl"), config=self.config)

    def test_preparation_is_stable_and_preserves_pages_metadata_and_content(self) -> None:
        """재준비 시 같은 식별자·JSONL을 생성하고 페이지와 추출 메타데이터를 보존한다."""
        original = "# Operations\n\nManufacturer: Offline Robotics\n\n<!-- page: 2 -->\n\nRobot payload is 20 kg.\n"
        first = self.prepare("operations.md", original)
        first_jsonl = first.jsonl_path.read_bytes()
        second = self.prepare("operations.md", original)
        self.assertEqual(first.manual_id, second.manual_id)
        self.assertEqual(first_jsonl, second.jsonl_path.read_bytes())
        raw, serialized, chunks = bulk_manuals.read_prepared_manual(second)
        self.assertEqual(raw.decode("utf-8"), original)
        self.assertEqual(hashlib.sha256(serialized).hexdigest(), second.jsonl_hash)
        self.assertEqual(chunks[-1].page_number, 2)
        self.assertEqual(chunks[-1].metadata.manufacturers, ["Offline Robotics"])

    def test_changed_markdown_or_jsonl_is_rejected_before_storage(self) -> None:
        """준비 뒤 변경한 파일은 DB 연결과 색인 변경 전에 실패한다."""
        for target in ("markdown_path", "jsonl_path"):
            with self.subTest(target=target):
                manual = self.prepare("operations.md", "# Operations\n\nStored body.\n")
                getattr(manual, target).write_bytes(b"changed after preparation")
                with self.assertRaises(ManualInputError):
                    bulk_manuals.import_prepared_manuals(
                        [manual], source_root=str(self.directory), family_keys={str(manual.manual_id): "operations"},
                        config=self.config,
                    )
        self.ensure.assert_not_called()

    def test_jsonl_wrong_document_or_order_is_rejected(self) -> None:
        """JSONL 지문이 맞더라도 다른 문서나 잘못된 청크 순서를 허용하지 않는다."""
        manual = self.prepare("operations.md", "# Operations\n\nStored body.\n")
        records = [json.loads(line) for line in manual.jsonl_path.read_text(encoding="utf-8").splitlines()]
        records[0]["chunk_index"] = 99
        serialized = "".join(json.dumps(record) + "\n" for record in records).encode("utf-8")
        manual.jsonl_path.write_bytes(serialized)
        tampered = manual.model_copy(update={"jsonl_hash": hashlib.sha256(serialized).hexdigest()})
        with self.assertRaises(ManualInputError):
            bulk_manuals.read_prepared_manual(tampered)

    def test_repeated_import_uses_jsonl_once_and_skips_existing_content(self) -> None:
        """첫 등록에 JSONL을 그대로 저장하고 재실행은 같은 문서·청크를 보존하며 색인을 점검한다."""
        manual = self.prepare("operations.md", "# Operations\n\nStored body.\n")
        arguments = {
            "source_root": str(self.directory), "family_keys": {str(manual.manual_id): "operations"},
            "config": self.config,
        }
        first = bulk_manuals.import_prepared_manuals([manual], **arguments)
        prepared_chunks = [chunk.model_dump(mode="json") for chunk in bulk_manuals.read_prepared_manual(manual)[2]]
        self.assertEqual(self.chunks[manual.manual_id], prepared_chunks)
        self.assertEqual((first["registered"], first["skipped"]), (1, 0))
        self.ensure.reset_mock()
        second = bulk_manuals.import_prepared_manuals([manual], **arguments)
        self.assertEqual((second["registered"], second["skipped"]), (0, 1))
        self.assertEqual(len(self.documents), 1)
        self.assertEqual(self.chunks[manual.manual_id], prepared_chunks)
        self.assertEqual(self.ensure.call_count, 2)
        self.assertTrue(self.ensure.call_args.kwargs["force"])

    def test_newer_family_replaces_only_owned_unreferenced_document(self) -> None:
        """같은 계열의 이전 등록과 해당 벡터·파일만 제거하고 다른 계열은 보존한다."""
        old = self.prepare("old.md", "# Operations\n\nPrevious instructions.\n")
        unrelated = self.prepare("other.md", "# Calibration\n\nCalibration instructions.\n")
        root = str(self.directory)
        bulk_manuals.import_prepared_manuals(
            [old, unrelated], source_root=root,
            family_keys={str(old.manual_id): "operations", str(unrelated.manual_id): "calibration"},
            config=self.config,
        )
        new = self.prepare("new.md", "# Operations\n\nCurrent instructions.\n")
        result = bulk_manuals.import_prepared_manuals(
            [new], source_root=root, family_keys={str(new.manual_id): "operations"}, config=self.config,
        )
        self.assertEqual(result["replaced"], 1)
        self.assertNotIn(old.manual_id, self.documents)
        self.assertIn(unrelated.manual_id, self.documents)
        self.assertIn(new.manual_id, self.documents)
        self.assertFalse((Path(self.config.manuals_directory) / str(old.manual_id)).exists())
        condition = self.client.delete.call_args.kwargs["points_selector"].filter.must_not[0]
        self.assertEqual(condition.key, "manual_id")
        self.assertEqual(set(condition.match.any), {str(new.manual_id), str(unrelated.manual_id)})

    def test_preexisting_upload_and_another_source_reference_are_preserved(self) -> None:
        """일반 업로드 문서와 다른 원본 계열에서 사용하는 문서는 교체 대상으로 삭제하지 않는다."""
        old = self.prepare("upload.md", "# Operations\n\nExisting upload.\n")
        upload_id = UUID(int=123)
        self.documents[upload_id] = (old.document_hash, False)
        self.chunks[upload_id] = []
        root = str(self.directory)
        first = bulk_manuals.import_prepared_manuals(
            [old], source_root=root, family_keys={str(old.manual_id): "operations"}, config=self.config,
        )
        self.assertEqual(first["manual_ids"][str(old.manual_id)], str(upload_id))
        new = self.prepare("new.md", "# Operations\n\nCurrent instructions.\n")
        result = bulk_manuals.import_prepared_manuals(
            [new], source_root=root, family_keys={str(new.manual_id): "operations"}, config=self.config,
        )
        self.assertEqual(result["replaced"], 0)
        self.assertIn(upload_id, self.documents)
        self.sources["another-source", "shared"] = new.manual_id
        newest = self.prepare("newest.md", "# Operations\n\nLatest instructions.\n")
        shared = bulk_manuals.import_prepared_manuals(
            [newest], source_root=root, family_keys={str(newest.manual_id): "operations"}, config=self.config,
        )
        self.assertEqual(shared["replaced"], 0)
        self.assertIn(new.manual_id, self.documents)

    def test_changed_duplicate_owner_moves_all_aliases_to_one_document(self) -> None:
        """같은 내용의 대표 파일이 바뀌어도 이전 별칭을 최신 문서로 옮겨 한 건만 유지한다."""
        original = self.prepare("original.md", "# Shared instructions\n\nRead all steps.\n")
        root = str(self.directory)
        bulk_manuals.import_prepared_manuals(
            [original], source_root=root, family_keys={str(original.manual_id): "original"}, config=self.config,
        )
        copy = self.prepare("copy.md", "Shared instructions\n\nRead all steps.\n")
        result = bulk_manuals.import_prepared_manuals(
            [copy], source_root=root, family_keys={str(copy.manual_id): "copy"},
            family_aliases={"original": str(copy.manual_id)}, config=self.config,
        )
        self.assertEqual(result["replaced"], 1)
        self.assertEqual(set(self.documents), {copy.manual_id})
        self.assertEqual(self.sources[root, "original"], copy.manual_id)
        self.assertEqual(self.sources[root, "copy"], copy.manual_id)

    def test_alias_cannot_replace_another_selected_family(self) -> None:
        """중복 별칭이 별도로 선택한 다른 문서 계열을 덮어쓰면 저장 전에 거부한다."""
        first = self.prepare("first.md", "First document body.")
        second = self.prepare("second.md", "Second document body.")
        with self.assertRaises(ManualInputError):
            bulk_manuals.import_prepared_manuals(
                [first, second], source_root=str(self.directory),
                family_keys={str(first.manual_id): "first", str(second.manual_id): "second"},
                family_aliases={"second": str(first.manual_id)}, config=self.config,
            )
        self.ensure.assert_not_called()

    def test_failed_vector_batch_preserves_fifty_documents_and_resumes_missing_only(self) -> None:
        """실제 벡터 저장이 중단돼도 정규 문서를 커밋하고 재실행은 기존 벡터를 재추론하지 않는다."""
        self.config = self.config.model_copy(update={"qdrant_vector_size": 2, "manual_index_batch_size": 5})
        prepared = [
            self.prepare(f"manual-{index}.md", f"Manual {index} contains unique operating instructions.\n")
            for index in range(50)
        ]
        arguments = {
            "source_root": str(self.directory),
            "family_keys": {str(manual.manual_id): f"manual-{index}" for index, manual in enumerate(prepared)},
            "config": self.config,
        }
        client = QdrantClient(":memory:")
        self.addCleanup(client.close)
        self.ensure.side_effect = indexing.ensure_index
        with (
            patch.object(bulk_manuals, "QdrantClient", return_value=client),
            patch.object(client, "close"),
            patch.object(indexing.search_models, "embed_many") as embed,
        ):
            embed.side_effect = [[[1.0, 0.0]] * 5, SearchServiceError("offline interrupted embedding")]
            with self.assertRaisesRegex(ManualStorageError, "원본·JSONL·DB 등록은 완료"):
                bulk_manuals.import_prepared_manuals(prepared, **arguments)
            self.assertEqual((len(self.documents), len(self.sources), self.commits), (50, 50, 1))
            self.assertEqual(sum(len(chunks) for chunks in self.chunks.values()), 50)
            collection = self.index_state[1]
            self.assertEqual(client.count(collection, exact=True).count, 5)
            self.assertGreaterEqual(
                (datetime.now(timezone.utc) - self.index_state[2]).total_seconds(),
                self.config.index_check_interval_seconds,
            )
            previous = client.scroll(collection, limit=50, with_payload=True)[0]
            previous_texts = {point.payload["content"] for point in previous}
            embed.reset_mock()
            embed.side_effect = None
            embed.return_value = [[1.0, 0.0]] * 5
            result = bulk_manuals.import_prepared_manuals(prepared, **arguments)
            self.assertEqual((result["registered"], result["skipped"], result["chunk_count"]), (0, 50, 50))
            self.assertEqual(result["collection"], collection)
            self.assertEqual(len(client.get_collections().collections), 1)
            self.assertEqual(client.count(collection, exact=True).count, 50)
            self.assertEqual(embed.call_count, 9)
            embedded_texts = {content for call in embed.call_args_list for content in call.args[0]}
            self.assertFalse(previous_texts & embedded_texts)

    def test_failed_orphan_cleanup_is_retried_after_old_document_was_committed_away(self) -> None:
        """교체 벡터 정리가 실패해도 재실행에서 이전 SQL 식별자 없이 고아 벡터를 제거한다."""
        self.config = self.config.model_copy(update={"qdrant_vector_size": 2, "manual_index_batch_size": 1})
        client = QdrantClient(":memory:")
        self.addCleanup(client.close)
        self.ensure.side_effect = indexing.ensure_index
        with (
            patch.object(bulk_manuals, "QdrantClient", return_value=client),
            patch.object(client, "close"),
            patch.object(indexing.search_models, "embed_many", return_value=[[1.0, 0.0]]),
        ):
            old = self.prepare("old.md", "Previous operating instructions.\n")
            arguments = {"source_root": str(self.directory), "config": self.config}
            first = bulk_manuals.import_prepared_manuals(
                [old], family_keys={str(old.manual_id): "operations"}, **arguments,
            )
            new = self.prepare("new.md", "Current operating instructions.\n")
            with patch.object(client, "delete", side_effect=SearchServiceError("offline interrupted cleanup")):
                with self.assertRaisesRegex(ManualStorageError, "교체 벡터 정리를 완료하지 못"):
                    bulk_manuals.import_prepared_manuals(
                        [new], family_keys={str(new.manual_id): "operations"}, **arguments,
                    )
            self.assertEqual(set(self.documents), {new.manual_id})
            self.assertEqual(client.count(first["collection"], exact=True).count, 2)
            repeated = bulk_manuals.import_prepared_manuals(
                [new], family_keys={str(new.manual_id): "operations"}, **arguments,
            )
            self.assertEqual((repeated["registered"], repeated["skipped"]), (0, 1))
            points = client.scroll(first["collection"], limit=10, with_payload=True)[0]
            self.assertEqual([point.payload["manual_id"] for point in points], [str(new.manual_id)])


if __name__ == "__main__":
    unittest.main()
