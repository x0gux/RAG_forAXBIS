"""실제 임시 파일과 모의 DB·모델로 Markdown 등록의 저장·실패 정리를 검증한다."""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch
from uuid import uuid4

import psycopg
from pydantic import ValidationError
from qdrant_client import models
from qdrant_client.http.exceptions import ResponseHandlingException

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {
        "DATABASE_PASSWORD": "test-database-key", "POSTGRES_ADMIN_PASSWORD": "test-admin-key",
        "QDRANT_API_KEY": "test-vector-key", "LLM_API_KEY": "test-model-key",
    }),
):
    from app.core.config import Settings
    from app.schemas import ManualChunk, ManualCreateRequest, ManualCreateResponse, ManualMetadata
    from app.services import ManualConflictError, ManualInputError, ManualStorageError, SearchServiceError
    from app.services import manuals


class MarkdownRegistrationTests(unittest.TestCase):
    """원문·JSONL·SQL·벡터가 함께 저장되며 부분 실패를 완료로 표시하지 않는지 확인한다."""

    def setUp(self) -> None:
        """임시 보관 폴더와 외부 접속 없는 등록 의존성을 준비한다."""
        self.directory = tempfile.TemporaryDirectory(prefix="llmrag-manual-test-")
        self.addCleanup(self.directory.cleanup)
        self.config = Settings(
            _env_file=None, database_password="test-database-key", qdrant_api_key=None,
            manuals_directory=self.directory.name, manual_index_batch_size=1,
        )
        self.payload = ManualCreateRequest(
            title="original", filename="original.md",
            markdown="# Communication\r\n\r\nSet baud rate using P100.\r\n\r\n| Parameter | Value |\r\n| --- | --- |\r\n| P100 | 9600 |\r\n",
        )
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connection.execute.return_value.fetchone.return_value = ("inserted",)
        self.connect = self.enterContext(
            patch.object(manuals.psycopg, "connect", return_value=self.connection),
        )
        self.client = MagicMock()
        self.client.upsert.return_value.status = models.UpdateStatus.COMPLETED
        self.client.get_collection.return_value = SimpleNamespace(
            config=SimpleNamespace(params=SimpleNamespace(vectors=models.VectorParams(
                size=self.config.qdrant_vector_size, distance=models.Distance(self.config.qdrant_distance),
            ))),
        )
        self.client_type = self.enterContext(
            patch.object(manuals, "QdrantClient", return_value=self.client),
        )
        self.ensure = self.enterContext(
            patch.object(manuals, "ensure_index", return_value=(self.config.qdrant_collection, [])),
        )
        self.counter = self.enterContext(
            patch.object(manuals.search_models, "count_embedding_tokens", side_effect=len),
        )
        self.embed = self.enterContext(
            patch.object(manuals.search_models, "embed", return_value=[0.5] * self.config.qdrant_vector_size),
        )

    def test_success_preserves_original_and_matches_jsonl_sql_vector_payloads(self) -> None:
        """추가 입력 없이 원문과 JSONL·SQL·Qdrant에 같은 청크와 미확인 정보를 등록한다."""
        response = manuals.register_manual(self.payload, config=self.config)
        source_path = Path(self.directory.name) / response.source_path
        jsonl_path = Path(self.directory.name) / response.jsonl_path
        self.assertEqual(source_path.read_bytes(), self.payload.markdown.encode("utf-8"))
        records = [json.loads(line) for line in jsonl_path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(response.page_count, 0)
        self.assertEqual(response.chunk_count, len(records))
        self.assertGreater(response.chunk_count, 1)
        for record in records:
            chunk = ManualChunk.model_validate(record)
            self.assertEqual(chunk.manual_id, response.manual_id)
            self.assertEqual(chunk.source_filename, "original.md")
            self.assertIsNone(chunk.page_number)
            self.assertEqual(chunk.section_path, ["Communication"])
            self.assertTrue({"manufacturer", "equipment_model", "language"}.isdisjoint(record))
            self.assertEqual(chunk.metadata, ManualMetadata())
        points = [point for call in self.client.upsert.call_args_list for point in call.kwargs["points"]]
        self.assertEqual([point.payload for point in points], records)
        self.assertTrue(all(call.kwargs["wait"] for call in self.client.upsert.call_args_list))
        rows = self.connection.cursor.return_value.__enter__.return_value.executemany.call_args.args[1]
        self.assertEqual([row[3].obj for row in rows], records)
        self.assertEqual([row[2] for row in rows], list(range(response.chunk_count)))
        self.assertEqual(self.connection.__exit__.call_args.args, (None, None, None))
        self.assertEqual(self.embed.call_count, response.chunk_count)
        self.assertTrue(all(call.kwargs["truncate"] is False for call in self.embed.call_args_list))
        self.client.delete.assert_not_called()
        self.client.close.assert_called_once()
        sql, parameters = self.connection.execute.call_args.args
        self.assertTrue(all(field not in sql for field in ("manufacturer", "equipment_model", "language")))
        self.assertEqual(parameters[1:3], ("original", "original.md"))
        self.assertEqual(parameters[3], response.jsonl_path)
        self.ensure.assert_called_once_with(self.client, config=self.config, connection=self.connection)
        self.assertEqual(response.metadata, ManualMetadata())

    def test_published_collection_is_used_for_upload_and_failed_upload_cleanup(self) -> None:
        """게시된 물리 컬렉션으로 등록하고 실패한 새 포인트만 같은 컬렉션에서 정리한다."""
        self.ensure.return_value = ("offline-active-generation", [])
        self.client.upsert.return_value.status = models.UpdateStatus.ACKNOWLEDGED
        with self.assertRaises(ManualStorageError):
            manuals.register_manual(self.payload, config=self.config)
        self.client.get_collection.assert_called_once_with("offline-active-generation")
        self.assertTrue(all(
            call.kwargs["collection_name"] == "offline-active-generation" for call in self.client.upsert.call_args_list
        ))
        self.assertEqual(self.client.delete.call_args.kwargs["collection_name"], "offline-active-generation")

    def test_extracted_metadata_is_shared_by_response_and_all_storage_payloads(self) -> None:
        """키 없는 업로드에서 추출한 복수 모델 정보를 응답·청크·DB·색인에 함께 보관한다."""
        payload = self.payload.model_copy(update={"markdown": (
            "# Robot manual\n\nManufacturer: Offline Robotics\n\n"
            "Robot models: R-10, R-20\n\nManual version: 2.1\n\n"
            "## Communication\n\nSet baud rate using P100.\n"
        )})
        response = manuals.register_manual(payload, config=self.config.model_copy(update={"llm_api_key": None}))
        expected = {
            "manufacturers": ["Offline Robotics"], "robot_models": ["R-10", "R-20"],
            "manual_versions": ["2.1"],
        }
        self.assertEqual(response.metadata.model_dump(), expected)
        records = [
            json.loads(line) for line in
            (Path(self.directory.name) / response.jsonl_path).read_text(encoding="utf-8").splitlines()
        ]
        self.assertTrue(all(record["metadata"] == expected for record in records))
        rows = self.connection.cursor.return_value.__enter__.return_value.executemany.call_args.args[1]
        points = [point for call in self.client.upsert.call_args_list for point in call.kwargs["points"]]
        self.assertEqual([row[3].obj for row in rows], records)
        self.assertEqual([point.payload for point in points], records)

    def test_metadata_validation_trims_deduplicates_and_rejects_empty_values(self) -> None:
        """공통 검증 계층에서 값의 표기를 정리하고 빈 메타데이터 항목을 거부한다."""
        metadata = ManualMetadata(
            manufacturers=[" Offline Robotics ", "offline robotics"],
            robot_models=[" R-10 ", "r-10", "R-20"],
            manual_versions=[" Rev A ", "rev a"],
        )
        self.assertEqual(metadata.model_dump(), {
            "manufacturers": ["Offline Robotics"], "robot_models": ["R-10", "R-20"],
            "manual_versions": ["Rev A"],
        })
        for field in ("manufacturers", "robot_models", "manual_versions"):
            with self.subTest(field=field), self.assertRaises(ValidationError):
                ManualMetadata(**{field: ["   "]})

    def test_duplicate_rolls_back_without_creating_files_or_vectors(self) -> None:
        """동일 문서 충돌 시 보관 파일·새 벡터를 만들거나 성공으로 응답하지 않는다."""
        self.connection.execute.return_value.fetchone.return_value = None
        with self.assertRaises(ManualConflictError):
            manuals.register_manual(self.payload, config=self.config)
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        self.embed.assert_not_called()
        self.client.upsert.assert_not_called()
        self.client.delete.assert_not_called()
        self.assertIs(self.connection.__exit__.call_args.args[0], ManualConflictError)
        self.client.close.assert_called_once()

    def test_database_error_is_sanitized_and_does_not_write_files(self) -> None:
        """DB 실패의 내부 접속 정보가 응답으로 전파되지 않는지 확인한다."""
        self.connect.side_effect = psycopg.OperationalError("private-connection-detail")
        with self.assertRaises(ManualStorageError) as raised:
            manuals.register_manual(self.payload, config=self.config)
        self.assertNotIn("private-connection-detail", str(raised.exception))
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        self.client.upsert.assert_not_called()
        self.client.close.assert_called_once()

    def test_missing_password_does_not_open_a_storage_connection(self) -> None:
        """비밀번호가 없는 설정으로 불완전한 DB 연결을 시도하지 않는다."""
        config = self.config.model_copy(update={"database_password": None})
        with self.assertRaises(ManualStorageError):
            manuals.register_manual(self.payload, config=config)
        self.connect.assert_not_called()
        self.client_type.assert_not_called()

    def test_vector_configuration_mismatch_does_not_overwrite_collection(self) -> None:
        """기존 컬렉션과 벡터 설정이 다르면 데이터 변경 없이 실패한다."""
        self.client.get_collection.return_value.config.params.vectors = models.VectorParams(
            size=1, distance=models.Distance.COSINE,
        )
        with self.assertRaises(ManualStorageError):
            manuals.register_manual(self.payload, config=self.config)
        self.client.upsert.assert_not_called()
        self.client.delete.assert_not_called()
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])

    def test_uncertain_upsert_removes_only_this_registration_points_and_files(self) -> None:
        """서버에 기록되었을 수 있는 실패 요청도 이번 청크 ID만 정리한다."""
        self.client.upsert.side_effect = ResponseHandlingException(RuntimeError("private-upsert-detail"))
        with self.assertRaises(ManualStorageError) as raised:
            manuals.register_manual(self.payload, config=self.config)
        self.assertNotIn("private-upsert-detail", str(raised.exception))
        submitted = self.client.upsert.call_args.kwargs["points"]
        cleanup = self.client.delete.call_args.kwargs
        self.assertTrue(cleanup["wait"])
        self.assertTrue({point.id for point in submitted}.issubset(set(cleanup["points_selector"].points)))
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        self.assertIs(self.connection.__exit__.call_args.args[0], ResponseHandlingException)
        self.client.close.assert_called_once()

    def test_embedding_failure_after_a_batch_rolls_back_all_registration_data(self) -> None:
        """부분 색인 뒤 모델 오류가 나면 이미 저장한 벡터와 파일도 제거한다."""
        self.embed.side_effect = [[0.5] * self.config.qdrant_vector_size, SearchServiceError("model unavailable")]
        with self.assertRaises(SearchServiceError):
            manuals.register_manual(self.payload, config=self.config)
        self.client.upsert.assert_called_once()
        self.client.delete.assert_called_once()
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        self.assertIs(self.connection.__exit__.call_args.args[0], SearchServiceError)

    def test_acknowledged_index_is_not_reported_as_completed(self) -> None:
        """요청 접수만 확인된 색인은 등록 완료로 응답하지 않고 정리한다."""
        self.client.upsert.return_value.status = models.UpdateStatus.ACKNOWLEDGED
        with self.assertRaises(ManualStorageError):
            manuals.register_manual(self.payload, config=self.config)
        self.client.delete.assert_called_once()
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        self.assertIs(self.connection.__exit__.call_args.args[0], ManualStorageError)

    def test_failed_compensation_is_reported_without_hiding_partial_state(self) -> None:
        """정리에도 실패하면 남은 데이터의 등록 ID를 포함해 운영 확인을 요청한다."""
        failure = ResponseHandlingException(RuntimeError("private-vector-detail"))
        self.client.upsert.side_effect = failure
        self.client.delete.side_effect = failure
        with self.assertRaises(ManualStorageError) as raised:
            manuals.register_manual(self.payload, config=self.config)
        self.assertIn("정리하지 못했습니다", str(raised.exception))
        self.assertNotIn("private-vector-detail", str(raised.exception))
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        self.client.close.assert_called_once()

    def test_file_error_rolls_back_sql_and_removes_created_directory(self) -> None:
        """원본 파일 쓰기에 실패하면 SQL을 롤백하고 생성한 빈 폴더도 정리한다."""
        with patch.object(Path, "write_text", side_effect=PermissionError("private-filesystem-detail")):
            with self.assertRaises(ManualStorageError) as raised:
                manuals.register_manual(self.payload, config=self.config)
        self.assertNotIn("private-filesystem-detail", str(raised.exception))
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        self.client.upsert.assert_not_called()
        self.assertIs(self.connection.__exit__.call_args.args[0], PermissionError)

    def test_parser_failure_does_not_create_storage_side_effects(self) -> None:
        """분할할 수 없는 문서는 DB·파일·벡터 저장 전에 거부한다."""
        with patch.object(manuals, "split_markdown", side_effect=ManualInputError("invalid Markdown")):
            with self.assertRaises(ManualInputError):
                manuals.register_manual(self.payload, config=self.config)
        self.connect.assert_not_called()
        self.client_type.assert_not_called()
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])

    def test_commit_failure_cleans_vectors_and_files(self) -> None:
        """커밋 실패의 보상 삭제도 색인 잠금 안에서 처리하고 성공으로 응답하지 않는다."""
        recovery_connection = MagicMock()
        recovery_connection.__enter__.return_value = recovery_connection
        self.connect.side_effect = [self.connection, recovery_connection]
        self.connection.__exit__.side_effect = psycopg.OperationalError("private-commit-detail")
        with self.assertRaises(ManualStorageError) as raised:
            manuals.register_manual(self.payload, config=self.config)
        self.assertNotIn("private-commit-detail", str(raised.exception))
        self.client.delete.assert_called_once()
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])
        sql, parameters = recovery_connection.execute.call_args.args
        self.assertEqual(sql, "DELETE FROM manual_documents WHERE manual_id = %s")
        cleanup_calls = recovery_connection.execute.call_args_list
        self.assertEqual(cleanup_calls[0].args, (
            "SELECT set_config('lock_timeout', %s, true)", (f"{self.config.index_lock_timeout_ms}ms",),
        ))
        self.assertEqual(cleanup_calls[1].args, (
            "SELECT pg_advisory_xact_lock(hashtext(%s))", (manuals.index_key(self.config),),
        ))
        point = self.client.upsert.call_args_list[0].kwargs["points"][0]
        self.assertEqual(str(parameters[0]), point.payload["manual_id"])

    def test_renamed_file_uses_same_content_fingerprint(self) -> None:
        """파일 이름과 자동 문서명이 바뀌어도 같은 원문은 동일한 중복 기준을 사용한다."""
        manuals.register_manual(self.payload, config=self.config)
        first_hash = self.connection.execute.call_args.args[1][-1]
        renamed = self.payload.model_copy(update={"title": "renamed", "filename": "renamed.md"})
        manuals.register_manual(renamed, config=self.config)
        renamed_hash = self.connection.execute.call_args.args[1][-1]
        self.assertEqual(first_hash, renamed_hash)
        changed = self.payload.model_copy(update={"markdown": "# Changed\n\nDifferent original."})
        manuals.register_manual(changed, config=self.config)
        self.assertNotEqual(first_hash, self.connection.execute.call_args.args[1][-1])

    def test_uncertain_compensation_preserves_possible_committed_artifacts(self) -> None:
        """커밋과 SQL 보상의 결과가 불확실하면 실제 저장됐을 수 있는 원본·벡터를 지우지 않는다."""
        recovery = MagicMock()
        recovery.__enter__.return_value = recovery
        recovery.execute.side_effect = psycopg.OperationalError("private-cleanup-lock-detail")
        self.connect.side_effect = [self.connection, recovery]
        self.connection.__exit__.side_effect = psycopg.OperationalError("private-commit-detail")
        with self.assertRaises(ManualStorageError) as raised:
            manuals.register_manual(self.payload, config=self.config)
        self.assertIn("정리하지 못했습니다", str(raised.exception))
        self.assertNotIn("private", str(raised.exception))
        self.client.delete.assert_not_called()
        self.assertEqual(len(list(Path(self.directory.name).glob("*/source.md"))), 1)
        self.assertEqual(len(list(Path(self.directory.name).glob("*/chunks.jsonl"))), 1)


class ManualListingTests(unittest.TestCase):
    """등록 목록과 데이터 폴더 목록·등록이 내용 해시 기준으로 동작하는지 확인한다."""

    def setUp(self) -> None:
        """임시 데이터 폴더와 모의 DB·등록을 준비한다."""
        self.directory = tempfile.TemporaryDirectory(prefix="llmrag-source-test-")
        self.addCleanup(self.directory.cleanup)
        self.config = Settings(
            _env_file=None, database_password="test-database-key", qdrant_api_key=None,
            document_markdown_directory=self.directory.name,
        )
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connect = self.enterContext(
            patch.object(manuals.psycopg, "connect", return_value=self.connection),
        )
        self.register = self.enterContext(patch.object(
            manuals, "register_manual",
            return_value=ManualCreateResponse(
                manual_id=uuid4(), page_count=0, chunk_count=2,
                source_path="registered/source.md", jsonl_path="registered/chunks.jsonl",
                metadata=ManualMetadata(),
            ),
        ))

    def test_document_list_returns_summaries_in_stored_order(self) -> None:
        """등록 매뉴얼의 식별자·제목·원본 파일명을 저장 순서대로 매핑한다."""
        rows = [
            (uuid4(), "첫 매뉴얼", "first.md", datetime(2026, 1, 1, tzinfo=timezone.utc)),
            (uuid4(), "둘째 매뉴얼", "second.md", datetime(2026, 1, 2, tzinfo=timezone.utc)),
        ]
        self.connection.execute.return_value.fetchall.return_value = rows
        summaries = manuals.list_registered_manuals(config=self.config)
        self.assertEqual([
            (item.manual_id, item.title, item.source_filename, item.created_at) for item in summaries
        ], rows)
        self.assertIn("ORDER BY created_at DESC", self.connection.execute.call_args.args[0])

    def test_source_list_marks_registered_by_content_hash(self) -> None:
        """내용이 같으면 파일명과 무관하게 등록된 것으로 표시하고 .md만 나열한다."""
        first = b"# First\n"
        second = b"# Second\n"
        (Path(self.directory.name) / "one.md").write_bytes(first)
        (Path(self.directory.name) / "two.md").write_bytes(second)
        (Path(self.directory.name) / "notes.txt").write_bytes(b"skip")
        (Path(self.directory.name) / "nested").mkdir()
        registered_hash = hashlib.sha256(first).hexdigest()
        self.connection.execute.return_value.fetchall.return_value = [(registered_hash,)]
        sources = manuals.list_markdown_sources(config=self.config)
        self.assertEqual(
            [(item.filename, item.registered) for item in sources],
            [("one.md", True), ("two.md", False)],
        )
        query, params = self.connection.execute.call_args.args
        self.assertIn("document_hash = ANY", query)
        self.assertEqual(set(params[0]), {hashlib.sha256(first).hexdigest(), hashlib.sha256(second).hexdigest()})

    def test_source_list_without_folder_returns_empty_without_db(self) -> None:
        """데이터 폴더가 아직 없으면 조회 없이 빈 목록을 반환한다."""
        self.config = self.config.model_copy(update={
            "document_markdown_directory": str(Path(self.directory.name) / "missing"),
        })
        self.assertEqual(manuals.list_markdown_sources(config=self.config), [])
        self.connect.assert_not_called()

    def test_source_import_reads_the_folder_file_and_registers_it(self) -> None:
        """폴더의 파일을 직접 읽어 제목을 파일명에서 만들고 등록 절차로 전달한다."""
        (Path(self.directory.name) / "one.md").write_bytes("# First\n".encode("utf-8"))
        response = manuals.import_markdown_source("one.md", config=self.config)
        self.assertEqual(response.chunk_count, 2)
        payload = self.register.call_args.args[0]
        self.assertEqual((payload.title, payload.filename), ("one", "one.md"))
        self.assertEqual(payload.markdown, "# First\n")

    def test_source_import_rejects_missing_or_invalid_files(self) -> None:
        """없는 파일과 빈 본문 파일을 등록 절차에 넘기지 않는다."""
        with self.assertRaises(ManualInputError):
            manuals.import_markdown_source("missing.md", config=self.config)
        (Path(self.directory.name) / "empty.md").write_bytes("   \n".encode("utf-8"))
        with self.assertRaises(ManualInputError):
            manuals.import_markdown_source("empty.md", config=self.config)
        self.register.assert_not_called()


if __name__ == "__main__":
    unittest.main()
