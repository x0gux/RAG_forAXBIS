"""실제 메모리 Qdrant와 가짜 DB로 색인 서명·복구·세대 전환을 검증한다."""

import hashlib
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import UUID

import psycopg
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ResponseHandlingException

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {
        "DATABASE_PASSWORD": "offline-index-database-key",
        "POSTGRES_ADMIN_PASSWORD": "offline-index-admin-key",
        "QDRANT_API_KEY": "offline-index-vector-key",
        "LLM_API_KEY": "offline-index-llm-key",
    }),
):
    from app.core.config import Settings
    from app.schemas import ManualChunk, ManualMetadata
    from app.services import SearchServiceError, indexing


class IndexRecoveryTests(unittest.TestCase):
    """커밋된 청크의 복구와 기존 색인을 보존하는 새 세대 공개를 확인한다."""

    def setUp(self) -> None:
        """임시 원본 폴더와 메모리 Qdrant·DB·임베딩 대역을 준비한다."""
        self.directory = tempfile.TemporaryDirectory(prefix="llmrag-index-test-")
        self.addCleanup(self.directory.cleanup)
        self.config = Settings(
            _env_file=None, database_password="offline-index-database-key", qdrant_api_key=None,
            qdrant_url="https://index.invalid", qdrant_collection="offline-manual-index",
            qdrant_vector_size=2, qdrant_distance="Cosine", manuals_directory=self.directory.name,
            embedding_model="fixtures/Offline/Embedding-A", models_directory="fixtures",
            model_revisions={"Offline/Embedding-A": "revision-a"}, manual_index_batch_size=2,
            index_check_interval_seconds=60, index_lock_timeout_ms=5000,
        )
        self.client = QdrantClient(":memory:")
        self.addCleanup(self.client.close)
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connection.execute.return_value.fetchone.return_value = None
        self.connection.execute.return_value.fetchall.return_value = []
        self.cursor = self.connection.cursor.return_value.__enter__.return_value
        self.cursor.fetchmany.side_effect = [[], []]
        self.manual_id = UUID(int=401)
        self.chunks = [
            ManualChunk(
                manual_id=self.manual_id, chunk_id=UUID(int=501 + index), chunk_index=index,
                title="Offline operations", source_filename="operations.md", block_type="text",
                content=f"Stored canonical paragraph {index + 1}.",
                metadata=ManualMetadata(
                    manufacturers=["Offline Robotics"], robot_models=["R-10"], manual_versions=["1.0"],
                ),
            )
            for index in range(2)
        ]
        self.connect = self.enterContext(
            patch.object(indexing.psycopg, "connect", return_value=self.connection),
        )
        self.embed = self.enterContext(
            patch.object(indexing.search_models, "embed_many", side_effect=lambda texts, **kwargs: [[0.0, 1.0] for _ in texts]),
        )
        self.counter = self.enterContext(
            patch.object(indexing.search_models, "count_embedding_tokens", side_effect=len),
        )

    def store_source(self, content: bytes) -> Path:
        """등록 원문의 바이트와 해시를 일치시키고 DB 문서 행을 준비한다."""
        directory = Path(self.directory.name) / str(self.manual_id)
        directory.mkdir()
        path = directory / "source.md"
        path.write_bytes(content)
        self.connection.execute.return_value.fetchall.return_value = [(
            self.manual_id, "Offline operations", "operations.md", hashlib.sha256(content).hexdigest(),
        )]
        return path

    def old_index(self, chunks: list[ManualChunk], *, signature: str | None = None) -> str:
        """기존 포인트와 검사 기한이 지난 색인 상태를 준비한다."""
        collection = "offline-active-old"
        self.client.create_collection(
            collection_name=collection,
            vectors_config=models.VectorParams(size=2, distance=models.Distance.COSINE),
        )
        if chunks:
            self.client.upsert(collection, points=[
                models.PointStruct(id=str(chunk.chunk_id), vector=[1.0, 0.0], payload=chunk.model_dump(mode="json"))
                for chunk in chunks
            ], wait=True)
        self.connection.execute.return_value.fetchone.return_value = (
            signature or indexing.index_signature(self.config), collection,
            datetime.now(timezone.utc) - timedelta(seconds=120),
        )
        return collection

    def test_signature_changes_only_for_dense_index_semantics(self) -> None:
        """모델·revision·분할·벡터 설정이 달라지면 새 색인 서명이 필요한지 확인한다."""
        original = indexing.index_signature(self.config)
        self.assertRegex(original, r"^[0-9a-f]{64}$")
        changes = (
            {"embedding_model": str(Path(self.config.models_directory) / "Offline/Embedding-B"),
             "model_revisions": {"Offline/Embedding-B": "revision-b"}},
            {"model_revisions": {"Offline/Embedding-A": "revision-b"}},
            {"embedding_max_length": self.config.embedding_max_length - 1},
            {"manual_chunk_max_characters": self.config.manual_chunk_max_characters - 1},
            {"manual_table_max_characters": self.config.manual_table_max_characters - 1},
            {"qdrant_vector_size": 3},
            {"qdrant_distance": "Dot"},
        )
        for change in changes:
            with self.subTest(change=change):
                self.assertNotEqual(original, indexing.index_signature(self.config.model_copy(update=change)))

    def test_signature_ignores_secrets_generation_reranking_and_execution_options(self) -> None:
        """키·답변 모델·재정렬·실행 장치 변경이 불필요한 재색인을 유발하지 않는다."""
        original = indexing.index_signature(self.config)
        changes = (
            {"database_password": "different-offline-database-key"},
            {"llm_api_key": "different-offline-llm-key", "qdrant_api_key": "different-offline-vector-key"},
            {"openai_models": {"offline-answer-model": ["high"]}},
            {"reranker_model": "offline-reranker-model"},
            {"model_device": "offline-device"},
            {"manual_index_batch_size": 4, "index_check_interval_seconds": 120, "index_lock_timeout_ms": 7000},
            {"model_revisions": {**self.config.model_revisions, "Offline/Reranker-B": "unrelated-revision"}},
        )
        for change in changes:
            with self.subTest(fields=list(change)):
                self.assertEqual(original, indexing.index_signature(self.config.model_copy(update=change)))

    def test_missing_points_are_repaired_without_overwriting_existing_vectors(self) -> None:
        """동일 서명의 색인에서는 누락된 UUID만 임베딩하고 기존 벡터를 보존한다."""
        self.store_source(b"Stored canonical paragraph 1.\n\nStored canonical paragraph 2.\n")
        old = self.old_index(self.chunks[:1])
        extra_id = str(UUID(int=9999))
        self.client.upsert(old, points=[models.PointStruct(
            id=extra_id, vector=[1.0, 0.0], payload={"unmanaged": "preserve"},
        )], wait=True)
        rows = [
            (chunk.chunk_id, chunk.manual_id, chunk.chunk_index, chunk.model_dump(mode="json"))
            for chunk in self.chunks
        ]
        self.cursor.fetchmany.side_effect = [rows, []]
        active, manual_ids = indexing.ensure_index(self.client, config=self.config, connection=self.connection)
        self.assertEqual((active, manual_ids), (old, [str(self.manual_id)]))
        self.embed.assert_called_once_with([self.chunks[1].content], truncate=False)
        points = self.client.retrieve(old, [str(chunk.chunk_id) for chunk in self.chunks], with_vectors=True)
        vectors = {str(point.id): point.vector for point in points}
        self.assertEqual(vectors[str(self.chunks[0].chunk_id)], [1.0, 0.0])
        self.assertEqual(vectors[str(self.chunks[1].chunk_id)], [0.0, 1.0])
        self.assertEqual(self.client.retrieve(old, [extra_id])[0].payload, {"unmanaged": "preserve"})
        self.connect.assert_not_called()
        self.connection.__exit__.assert_not_called()

    def test_same_dimension_model_change_builds_a_new_collection_and_preserves_old(self) -> None:
        """차원이 같아도 다른 모델의 벡터를 기존 컬렉션에 섞지 않는다."""
        self.store_source(b"# Offline operations\n\nStored canonical paragraph 1.\n")
        old = self.old_index(self.chunks[:1])
        config = self.config.model_copy(update={
            "model_revisions": {"Offline/Embedding-A": "revision-b"},
        })
        active, manual_ids = indexing.ensure_index(self.client, config=config, connection=self.connection)
        self.assertNotEqual(active, old)
        old_point = self.client.retrieve(old, [str(self.chunks[0].chunk_id)], with_vectors=True)[0]
        self.assertEqual(old_point.vector, [1.0, 0.0])
        new_points, _ = self.client.scroll(active, with_vectors=True)
        self.assertTrue(new_points)
        self.assertTrue(all(point.vector == [0.0, 1.0] for point in new_points))
        self.assertEqual(manual_ids, [str(self.manual_id)])
        publications = [
            call for call in self.connection.execute.call_args_list
            if "INSERT INTO manual_index_state" in call.args[0]
        ]
        self.assertEqual(len(publications), 1)
        self.assertEqual(publications[0].args[1][2], active)

    def test_raw_crlf_rechunking_keeps_historical_jsonl_and_all_uuid_sets_consistent(self) -> None:
        """CRLF 해시를 보존해 다시 분할하고 새 JSONL·DB·벡터에 같은 UUID를 쓴다."""
        raw = (
            b"# Offline operations\r\n\r\nManufacturer: Offline Robotics\r\n"
            b"Robot models: R-10\r\nManual version: 1.0\r\n\r\n"
            b"Stored canonical paragraph 1. More detail for a smaller chunk limit.\r\n"
        )
        source = self.store_source(raw)
        historical = source.parent / "chunks.jsonl"
        historical.write_bytes(b"historical-artifact\n")
        old = self.old_index(self.chunks[:1])
        config = self.config.model_copy(update={"manual_chunk_max_characters": 31})
        active, manual_ids = indexing.ensure_index(self.client, config=config, connection=self.connection)
        self.assertNotEqual(active, old)
        self.assertEqual(source.read_bytes(), raw)
        self.assertEqual(historical.read_bytes(), b"historical-artifact\n")
        self.assertEqual(manual_ids, [str(self.manual_id)])
        file_updates = [
            call for call in self.connection.execute.call_args_list
            if "UPDATE manual_documents SET index_jsonl_path" in call.args[0]
        ]
        self.assertEqual(len(file_updates), 1)
        generated = Path(self.config.manuals_directory) / file_updates[0].args[1][0]
        self.assertNotEqual(generated, historical)
        records = [json.loads(line) for line in generated.read_text(encoding="utf-8").splitlines()]
        self.assertGreater(len(records), 1)
        self.assertTrue(all(len(record["content"]) <= 31 for record in records))
        points, _ = self.client.scroll(active, limit=100, with_payload=True)
        self.assertEqual({record["chunk_id"] for record in records}, {str(point.id) for point in points})
        inserted = [row for call in self.cursor.executemany.call_args_list for row in call.args[1]]
        self.assertEqual([row[3].obj for row in inserted], records)
        self.assertTrue(all(record["metadata"]["robot_models"] == ["R-10"] for record in records))

    def test_fresh_audit_interval_skips_chunk_scan_and_embedding(self) -> None:
        """최근 확인한 동일 서명은 저장소 설정만 확인하고 전체 청크를 다시 읽지 않는다."""
        self.store_source(b"Stored canonical paragraph 1.\n")
        old = self.old_index(self.chunks[:1])
        self.connection.execute.return_value.fetchone.return_value = (
            indexing.index_signature(self.config), old, datetime.now(timezone.utc),
        )
        active, manual_ids = indexing.ensure_index(self.client, config=self.config, connection=self.connection)
        self.assertEqual((active, manual_ids), (old, [str(self.manual_id)]))
        self.cursor.execute.assert_not_called()
        self.cursor.fetchmany.assert_not_called()
        self.embed.assert_not_called()
        self.counter.assert_not_called()

    def test_empty_canonical_store_does_not_load_models(self) -> None:
        """등록 문서가 없으면 빈 색인을 준비하며 모델·토크나이저를 실행하지 않는다."""
        active, manual_ids = indexing.ensure_index(self.client, config=self.config, connection=self.connection)
        self.assertTrue(self.client.collection_exists(active))
        self.assertEqual(self.client.count(active, exact=True).count, 0)
        self.assertEqual(manual_ids, [])
        self.embed.assert_not_called()
        self.counter.assert_not_called()

    def test_changed_source_hash_prevents_rebuild_publication(self) -> None:
        """등록 후 바뀐 원문을 정본으로 간주하지 않고 기존 색인을 유지한다."""
        source = self.store_source(b"Canonical source.\n")
        source.write_bytes(b"Changed source.\n")
        old = self.old_index(self.chunks[:1], signature="previous-signature")
        with self.assertRaises(SearchServiceError):
            indexing.ensure_index(self.client, config=self.config, connection=self.connection)
        self.assertEqual(len(self.client.retrieve(old, [str(self.chunks[0].chunk_id)])), 1)
        self.assertFalse(any("INSERT INTO manual_index_state" in call.args[0] for call in self.connection.execute.call_args_list))
        self.embed.assert_not_called()
        self.cursor.executemany.assert_not_called()

    def test_vector_failure_does_not_publish_or_replace_canonical_rows(self) -> None:
        """새 벡터 저장이 실패하면 기존 컬렉션과 DB 청크를 교체하지 않는다."""
        self.store_source(b"# Guide\n\nCanonical source.\n")
        old = self.old_index(self.chunks[:1], signature="previous-signature")
        with (
            patch.object(self.client, "upsert", side_effect=ResponseHandlingException(RuntimeError("private-index-error"))),
            self.assertRaises(SearchServiceError) as raised,
        ):
            indexing.ensure_index(self.client, config=self.config)
        self.assertNotIn("private-index-error", str(raised.exception))
        self.assertEqual(len(self.client.retrieve(old, [str(self.chunks[0].chunk_id)])), 1)
        self.assertFalse(any("INSERT INTO manual_index_state" in call.args[0] for call in self.connection.execute.call_args_list))
        self.cursor.executemany.assert_not_called()
        self.assertIs(self.connection.__exit__.call_args.args[0], ResponseHandlingException)

    def test_incomplete_new_collection_cannot_be_published(self) -> None:
        """색인 개수 검증이 맞지 않으면 새 세대를 공개하지 않는다."""
        self.store_source(b"# Guide\n\nCanonical source.\n")
        self.old_index(self.chunks[:1], signature="previous-signature")
        with (
            patch.object(self.client, "count", return_value=SimpleNamespace(count=0)),
            self.assertRaises(SearchServiceError),
        ):
            indexing.ensure_index(self.client, config=self.config, connection=self.connection)
        self.assertFalse(any("INSERT INTO manual_index_state" in call.args[0] for call in self.connection.execute.call_args_list))
        self.cursor.executemany.assert_not_called()

    def test_connection_failure_is_sanitized(self) -> None:
        """색인 상태 저장소에 연결하지 못하면 접속 정보 없이 실패를 알린다."""
        self.connect.side_effect = psycopg.OperationalError("private-index-dsn")
        with self.assertRaises(SearchServiceError) as raised:
            indexing.ensure_index(self.client, config=self.config)
        self.assertNotIn("private-index-dsn", str(raised.exception))
        self.assertTrue(raised.exception.__suppress_context__)
        self.embed.assert_not_called()

    def test_missing_collection_is_restored_even_inside_audit_interval(self) -> None:
        """상태 기록이 최신이어도 물리 컬렉션이 없으면 정규 청크에서 즉시 복구한다."""
        self.store_source(b"Stored canonical paragraph 1.\n\nStored canonical paragraph 2.\n")
        collection = "offline-missing-collection"
        self.connection.execute.return_value.fetchone.return_value = (
            indexing.index_signature(self.config), collection, datetime.now(timezone.utc),
        )
        self.cursor.fetchmany.side_effect = [[
            (chunk.chunk_id, chunk.manual_id, chunk.chunk_index, chunk.model_dump(mode="json"))
            for chunk in self.chunks
        ], []]
        active, manual_ids = indexing.ensure_index(self.client, config=self.config, connection=self.connection)
        self.assertEqual((active, manual_ids), (collection, [str(self.manual_id)]))
        self.assertEqual(self.client.count(active, exact=True).count, len(self.chunks))
        self.embed.assert_called_once_with([chunk.content for chunk in self.chunks], truncate=False)

    def test_mismatched_canonical_uuid_fails_without_embedding_or_publication(self) -> None:
        """SQL 행과 payload의 청크 UUID가 다르면 잘못된 자료로 색인을 복구하지 않는다."""
        self.store_source(b"Stored canonical paragraph 1.\n")
        self.old_index(self.chunks[:1])
        chunk = self.chunks[0]
        self.cursor.fetchmany.side_effect = [[
            (UUID(int=999), chunk.manual_id, chunk.chunk_index, chunk.model_dump(mode="json")),
        ], []]
        with self.assertRaises(SearchServiceError):
            indexing.ensure_index(self.client, config=self.config, connection=self.connection)
        self.embed.assert_not_called()
        self.assertFalse(any("INSERT INTO manual_index_state" in call.args[0] for call in self.connection.execute.call_args_list))


class ActiveCollectionTests(unittest.TestCase):
    """게시된 검색 세대 이름을 잠금 없이 읽는지 확인한다."""

    def setUp(self) -> None:
        """가짜 DB 트랜잭션과 실행 설정을 준비한다."""
        self.config = Settings(
            _env_file=None, database_password="offline-index-database-key",
            qdrant_url="https://index.invalid", qdrant_collection="offline-manual-index",
        )
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connect = self.enterContext(
            patch.object(indexing.psycopg, "connect", return_value=self.connection),
        )

    def test_returns_published_generation_name(self) -> None:
        """색인 상태 테이블에서 게시된 컬렉션 이름과 상태 키를 조회한다."""
        self.connection.execute.return_value.fetchone.return_value = ("offline-manual-index__gen-1",)
        self.assertEqual(
            indexing.active_collection(config=self.config), "offline-manual-index__gen-1",
        )
        query, params = self.connection.execute.call_args.args
        self.assertIn("manual_index_state", query)
        self.assertIn("collection_key", query)
        self.assertEqual(params[0], indexing.index_key(self.config))

    def test_returns_none_before_first_publication(self) -> None:
        """아직 게시된 세대가 없으면 이름 대신 없음을 반환한다."""
        self.connection.execute.return_value.fetchone.return_value = None
        self.assertIsNone(indexing.active_collection(config=self.config))

    def test_database_failure_is_not_hidden(self) -> None:
        """DB 실패를 내부 접속 문자열 노출 없이 검색 오류로 전달한다."""
        self.connect.side_effect = psycopg.OperationalError("private-index-dsn")
        with self.assertRaises(SearchServiceError) as raised:
            indexing.active_collection(config=self.config)
        self.assertNotIn("private-index-dsn", str(raised.exception))
        self.assertTrue(raised.exception.__suppress_context__)


if __name__ == "__main__":
    unittest.main()
