"""실제 메모리 검색 저장소로 인접 청크의 범위·호환성·중복과 추가 한도를 검증한다."""

import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import UUID

from pydantic import ValidationError
from qdrant_client import QdrantClient, models

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-context-key"}),
):
    from app.core.config import Settings
    from app.schemas import ManualChunk, ManualMetadata, RankedSource, Source
    from app.services import SearchServiceError
    from app.services.context import expand_neighbors


class NeighborContextTests(unittest.TestCase):
    """검색 근거에 같은 문맥의 이웃만 붙이고 기존 근거와 전체 후보 수를 보존하는지 확인한다."""

    def setUp(self) -> None:
        """앞뒤 한 청크를 조회하는 메모리 컬렉션과 공통 장비 정보를 준비한다."""
        self.config = Settings(
            _env_file=None, rag_neighbor_window=1, rag_neighbor_limit=8, rag_catalog_batch_size=2,
        )
        self.client = QdrantClient(":memory:")
        self.addCleanup(self.client.close)
        self.collection = "offline-context-fixture"
        self.client.create_collection(
            self.collection, vectors_config=models.VectorParams(size=2, distance=models.Distance.COSINE),
        )
        self.manual_id = UUID(int=100)
        self.metadata = ManualMetadata(
            manufacturers=["Maker A"], robot_models=["R-10"], manual_versions=["1.0"],
        )

    def make_source(self, index: int) -> Source:
        """고정된 문서·절의 줄 위치와 청크 순서를 가진 출처를 만든다."""
        return Source(
            manual_id=self.manual_id, chunk_id=UUID(int=1000 + index), chunk_index=index,
            title="Offline manual", section_path=["Communication"], content=f"Chunk {index}",
            metadata=self.metadata,
        )

    def add_sources(self, sources: list[Source]) -> None:
        """검색 색인에 저장하는 부가 필드를 포함해 테스트 출처를 보관한다."""
        self.client.upsert(self.collection, points=[
            models.PointStruct(
                id=str(source.chunk_id), vector=[1.0, 0.0], payload={
                    **source.model_dump(mode="json", exclude={"chunk_id"}),
                    "source_filename": "offline.md", "block_type": "table" if source.chunk_index == 2 else "text",
                },
            )
            for source in sources
        ])

    def test_anchor_precedes_neighbors_in_chunk_order_and_includes_table_context(self) -> None:
        """근거 뒤에 같은 절의 앞뒤 청크를 원문 순서로 붙이고 표도 함께 유지한다."""
        sources = [self.make_source(index) for index in range(4)]
        sources[2].content = "| Parameter | Value |\n| --- | --- |\n| P100 | 9600 |"
        self.add_sources(sources)
        ranked = [RankedSource(source=sources[1], score=0.9)]
        result = expand_neighbors(ranked, self.client, self.collection, 8, config=self.config)
        self.assertEqual([item.source for item in result], [sources[1], sources[0], sources[2]])
        self.assertEqual([item.score for item in result], [0.9, 0.9, 0.9])

    def test_other_document_section_device_version_and_unknown_metadata_are_excluded(self) -> None:
        """근접한 순번이어도 다른 문서·절·모델·버전이거나 장비 확인 수준이 다르면 제외한다."""
        anchor = self.make_source(2)
        accepted = self.make_source(1)
        outside = self.make_source(3)
        changes = [
            {"manual_id": UUID(int=200)},
            {"section_path": ["Safety"]},
            {"metadata": ManualMetadata(manufacturers=["Maker A"], robot_models=["R-20"], manual_versions=["1.0"])},
            {"metadata": ManualMetadata(manufacturers=["Maker A"], robot_models=["R-10"], manual_versions=["2.0"])},
            {"metadata": ManualMetadata()},
        ]
        rejected = [
            outside.model_copy(update={"chunk_id": UUID(int=2000 + index), **change})
            for index, change in enumerate(changes)
        ]
        self.add_sources([anchor, accepted, *rejected])
        result = expand_neighbors(
            [RankedSource(source=anchor, score=0.9)], self.client, self.collection, 8, config=self.config,
        )
        self.assertEqual([item.source for item in result], [anchor, accepted])

    def test_metadata_compatibility_ignores_case_and_value_order(self) -> None:
        """같은 장비·버전의 대소문자와 목록 순서 차이를 다른 문맥으로 취급하지 않는다."""
        anchor = self.make_source(1)
        anchor.metadata = ManualMetadata(
            manufacturers=["Maker A", "Maker B"], robot_models=["R-10", "R-20"], manual_versions=["Rev A"],
        )
        neighbor = self.make_source(2)
        neighbor.metadata = ManualMetadata(
            manufacturers=["maker b", "MAKER A"], robot_models=["r-20", "r-10"], manual_versions=["rev a"],
        )
        self.add_sources([anchor, neighbor])
        result = expand_neighbors(
            [RankedSource(source=anchor, score=0.9)], self.client, self.collection, 8, config=self.config,
        )
        self.assertEqual([item.source for item in result], [anchor, neighbor])

    def test_existing_anchors_and_seen_ids_are_not_reinserted_as_neighbors(self) -> None:
        """나중에 나올 검색 근거와 이전 라운드의 출처를 이웃으로 중복 추가하지 않는다."""
        sources = [self.make_source(index) for index in range(4)]
        self.add_sources(sources)
        ranked = [RankedSource(source=sources[1], score=0.9), RankedSource(source=sources[2], score=0.7)]
        result = expand_neighbors(
            ranked, self.client, self.collection, 8,
            config=self.config, excluded={str(sources[0].chunk_id)},
        )
        self.assertEqual([item.source for item in result], sources[1:])
        self.assertEqual([item.score for item in result], [0.9, 0.7, 0.7])

    def test_shared_neighbor_is_added_only_once(self) -> None:
        """두 근거의 문맥 창이 겹쳐도 같은 이웃 출처는 한 번만 전달한다."""
        sources = [self.make_source(index) for index in (1, 2, 3)]
        self.add_sources(sources)
        result = expand_neighbors(
            [RankedSource(source=sources[0], score=0.9), RankedSource(source=sources[2], score=0.8)],
            self.client, self.collection, 8, config=self.config,
        )
        self.assertEqual([item.source for item in result], sources)

    def test_remaining_budget_and_configured_neighbor_limit_cap_only_additions(self) -> None:
        """기존 근거는 남기고 남은 후보 수와 설정한 이웃 수 중 작은 값만 추가한다."""
        sources = [self.make_source(index) for index in range(5)]
        self.add_sources(sources)
        ranked = [RankedSource(source=sources[2], score=0.9)]
        for limit, configured, expected in ((2, 8, 2), (10, 1, 1)):
            with self.subTest(limit=limit, configured=configured):
                result = expand_neighbors(
                    ranked, self.client, self.collection, limit,
                    config=self.config.model_copy(update={"rag_neighbor_window": 2, "rag_neighbor_limit": configured}),
                )
                self.assertEqual(len(result), 1 + expected)
                self.assertEqual(result[0], ranked[0])

    def test_zero_limits_and_legacy_sources_skip_context_queries(self) -> None:
        """확장 설정이 꺼졌거나 이전 출처에 청크 순서가 없으면 저장소를 조회하지 않는다."""
        anchor = self.make_source(1)
        cases = [
            (anchor, 0, self.config),
            (anchor, 8, self.config.model_copy(update={"rag_neighbor_window": 0})),
            (anchor, 8, self.config.model_copy(update={"rag_neighbor_limit": 0})),
            (anchor.model_copy(update={"chunk_index": None}), 8, self.config),
        ]
        for source, limit, config in cases:
            with self.subTest(limit=limit, index=source.chunk_index):
                client = MagicMock()
                ranked = [RankedSource(source=source, score=0.9)]
                self.assertEqual(expand_neighbors(ranked, client, self.collection, limit, config=config), ranked)
                client.scroll.assert_not_called()

    def test_window_queries_paginate_without_vectors_and_sort_before_capping(self) -> None:
        """해당 문서의 순번 범위만 페이지 조회하고 원문 순서를 정한 뒤 추가 한도를 적용한다."""
        sources = [self.make_source(index) for index in range(7)]
        self.add_sources(sources)
        with patch.object(self.client, "scroll", wraps=self.client.scroll) as scroll:
            result = expand_neighbors(
                [RankedSource(source=sources[3], score=0.9)], self.client, self.collection, 4,
                config=self.config.model_copy(update={"rag_neighbor_window": 3}),
            )
        self.assertEqual([item.source.chunk_index for item in result], [3, 0, 1, 2, 4])
        self.assertEqual(scroll.call_count, 3)
        self.assertTrue(all(call.kwargs["limit"] == 2 for call in scroll.call_args_list))
        self.assertTrue(all(call.kwargs["with_vectors"] is False for call in scroll.call_args_list))
        for call in scroll.call_args_list:
            conditions = call.kwargs["scroll_filter"].must
            self.assertEqual(conditions[0].match.value, str(self.manual_id))
            self.assertEqual((conditions[1].range.gte, conditions[1].range.lte), (0, 6))

    def test_invalid_neighbor_is_sanitized_and_manual_chunk_index_stays_required(self) -> None:
        """깨진 이웃은 명시적 오류로 전달하고 새 등록 청크의 필수 순번 검증을 유지한다."""
        anchor = self.make_source(1)
        client = MagicMock()
        client.scroll.return_value = ([SimpleNamespace(
            id=str(UUID(int=9000)), payload={
                "manual_id": str(self.manual_id), "chunk_index": 2,
                "title": "private-source-detail", "content": "",
            },
        )], None)
        with self.assertRaises(SearchServiceError) as raised:
            expand_neighbors([RankedSource(source=anchor, score=0.9)], client, self.collection, 8, config=self.config)
        self.assertNotIn("private-source-detail", str(raised.exception))
        self.assertTrue(raised.exception.__suppress_context__)
        chunk = anchor.model_dump(exclude={"chunk_index"})
        with self.assertRaises(ValidationError):
            ManualChunk(**chunk, block_type="text", source_filename="offline.md")


if __name__ == "__main__":
    unittest.main()
