"""실제 메모리 색인으로 버전 범위와 문서 계열 확인 질문·충돌 응답 계약을 검증한다."""

import os
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch
from uuid import UUID

from pydantic import ValidationError
from qdrant_client import QdrantClient, models

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-version-key"}),
):
    from app.core.config import Settings
    from app.schemas import ManualMetadata, RAGDecision, Source
    from app.services import SearchServiceError
    from app.services.equipment import equipment_filter
    from app.services.versions import version_clarification, version_filter


class ManualVersionTests(unittest.TestCase):
    """알려진 버전만 선별하고 버전을 추측하거나 서로 다른 매뉴얼을 충돌로 오인하지 않는지 확인한다."""

    def setUp(self) -> None:
        """버전·장비 표기가 다른 메모리 문서들과 페이지 설정을 준비한다."""
        self.config = Settings(_env_file=None, rag_catalog_batch_size=2)
        self.client = QdrantClient(":memory:")
        self.addCleanup(self.client.close)
        self.collection = "offline-version-fixture"
        self.client.create_collection(
            self.collection, vectors_config=models.VectorParams(size=2, distance=models.Distance.COSINE),
        )
        payloads = [
            {"metadata": {"manufacturers": ["Maker A"], "robot_models": ["R-10"], "manual_versions": ["1.0"]}},
            {"metadata": {"manufacturers": ["Maker A"], "robot_models": ["R-10"], "manual_versions": ["2.0"]}},
            {"metadata": {"manufacturers": ["Maker A"], "robot_models": ["R-10"], "manual_versions": []}},
            {},
            {"metadata": {"manufacturers": ["Maker B"], "robot_models": ["R-20"], "manual_versions": ["9.9"]}},
            {"metadata": {"manufacturers": ["Maker A"], "robot_models": ["R-10"], "manual_versions": ["Rev.A"]}},
            {"metadata": {"manufacturers": ["Maker A"], "robot_models": ["R-10"], "manual_versions": ["rev.a"]}},
        ]
        self.client.upsert(self.collection, points=[
            models.PointStruct(id=index, vector=[1.0, 0.0], payload=payload)
            for index, payload in enumerate(payloads, start=1)
        ])
        self.equipment_scope = equipment_filter({"manufacturers": ["Maker A"], "robot_models": ["R-10"]})

    def filtered_ids(self, question: str) -> set[int]:
        """장비와 버전 조건을 함께 적용한 실제 메모리 검색 결과를 반환한다."""
        scope = version_filter(question, self.client, self.collection, self.equipment_scope, config=self.config)
        must = [self.equipment_scope]
        if scope is not None:
            must.append(scope)
        points, _ = self.client.scroll(self.collection, scroll_filter=models.Filter(must=must), limit=20)
        return {point.id for point in points}

    def make_source(self, document: int, title: str, versions: list[str]) -> Source:
        """같은 로봇의 문서 계열과 버전을 바꾸어 확인할 출처를 만든다."""
        return Source(
            manual_id=UUID(int=document), chunk_id=UUID(int=1000 + document), title=title,
            content="Offline source", metadata=ManualMetadata(
                manufacturers=["Maker A"], robot_models=["R-10"], manual_versions=versions,
            ),
        )

    def test_explicit_version_keeps_only_matching_and_unconfirmed_documents(self) -> None:
        """명시한 숫자 버전을 선택하면서 빈 버전과 이전 형식의 문서는 유지한다."""
        for question in ("R-10 버전 1.0 설정", "R-10 v1.0 설정", "R-10 매뉴얼 1.0 설정"):
            with self.subTest(question=question):
                self.assertEqual(self.filtered_ids(question), {1, 3, 4})

    def test_explicit_comparison_keeps_both_versions_and_case_variants(self) -> None:
        """버전 비교 목록과 개정 표기의 실제 저장 대소문자를 모두 검색 조건에 보존한다."""
        self.assertEqual(self.filtered_ids("버전1.0과2.0을 비교해줘"), {1, 2, 3, 4})
        self.assertEqual(self.filtered_ids("rev.a 매뉴얼 설정"), {3, 4, 6, 7})

    def test_unknown_requested_version_does_not_fallback_to_known_versions(self) -> None:
        """장비 범위에 없는 버전을 요청하면 다른 알려진 버전으로 대신 검색하지 않는다."""
        self.assertEqual(self.filtered_ids("R-10 버전 9.9에서 P100은 1.0 mm인가요?"), {3, 4})

    def test_unqualified_numbers_and_model_names_do_not_select_a_version(self) -> None:
        """설정값과 모델명의 숫자를 문서 버전으로 추측하지 않는다."""
        self.assertIsNone(version_filter(
            "R-10의 P100을 1.0 mm로 설정", self.client, self.collection, self.equipment_scope, config=self.config,
        ))
        self.client.upsert(self.collection, points=[models.PointStruct(
            id=8, vector=[1.0, 0.0], payload={"metadata": {
                "manufacturers": ["Maker A"], "robot_models": ["V2"], "manual_versions": ["1.0"],
            }},
        )])
        scope = equipment_filter({"manufacturers": ["Maker A"], "robot_models": ["V2"]})
        self.assertIsNone(version_filter("V2 설정", self.client, self.collection, scope, config=self.config))

    def test_ordinary_english_words_are_not_version_qualifiers(self) -> None:
        """영문 일반 단어의 접두 부분을 개정 표기로 오인하여 검색 범위를 없애지 않는다."""
        for question in ("reverse the motor", "very slow operation", "versioned setup", "revisionhistory"):
            with self.subTest(question=question):
                self.assertIsNone(version_filter(
                    question, self.client, self.collection, self.equipment_scope, config=self.config,
                ))

    def test_firmware_and_software_versions_are_not_manual_versions(self) -> None:
        """장비 소프트웨어 버전을 매뉴얼 개정판으로 취급하여 유효한 문서를 제외하지 않는다."""
        for question in (
            "R-10 firmware version 2.0의 P100", "R-10 펌웨어 버전2.0 설정",
            "software Rev.A settings", "소프트웨어 개정판2.0 설정",
        ):
            with self.subTest(question=question):
                self.assertIsNone(version_filter(
                    question, self.client, self.collection, self.equipment_scope, config=self.config,
                ))
        self.assertEqual(self.filtered_ids("firmware version2.0 문서의 매뉴얼 버전1.0"), {1, 3, 4})

    def test_catalog_pagination_uses_equipment_scope_without_vectors(self) -> None:
        """버전 목록을 장비 범위 안에서만 페이지 조회하고 벡터는 읽지 않는다."""
        with patch.object(self.client, "scroll", wraps=self.client.scroll) as scroll:
            version_filter("버전 1.0", self.client, self.collection, self.equipment_scope, config=self.config)
        self.assertEqual(scroll.call_count, 3)
        self.assertTrue(all(call.kwargs["scroll_filter"] == self.equipment_scope for call in scroll.call_args_list))
        self.assertTrue(all(call.kwargs["with_payload"] == ["metadata"] for call in scroll.call_args_list))
        self.assertTrue(all(call.kwargs["with_vectors"] is False for call in scroll.call_args_list))

    def test_invalid_version_metadata_is_not_reported_as_unknown(self) -> None:
        """깨진 버전 목록은 원문 노출 없는 검색 오류로 전달한다."""
        client = MagicMock()
        client.scroll.return_value = ([SimpleNamespace(payload={"metadata": {"manual_versions": [""]}})], None)
        with self.assertRaises(SearchServiceError) as raised:
            version_filter("버전 1.0", client, self.collection, None, config=self.config)
        self.assertTrue(raised.exception.__suppress_context__)

    def test_same_document_family_requests_version_with_actual_sources(self) -> None:
        """동일한 문서 계열의 버전이 다르면 최신판을 고르지 않고 적용 버전을 묻는다."""
        sources = [self.make_source(1, "operation_v1.0", ["1.0"]), self.make_source(2, "operation_v2.0", ["2.0"])]
        result = version_clarification("R-10 통신 설정", sources)
        self.assertIsNotNone(result)
        self.assertEqual(result.answer_mode, "manual")
        self.assertEqual(result.sources, sources)
        self.assertIn("1.0", result.answer)
        self.assertIn("2.0", result.answer)

    def test_keyed_version_suffixes_form_the_same_document_family(self) -> None:
        """명시적인 파일명 버전 키만 제거하여 같은 문서 계열을 확인한다."""
        sources = [
            self.make_source(1, "operation__manual_version=1.0", ["1.0"]),
            self.make_source(2, "operation__manual_version=2.0", ["2.0"]),
        ]
        self.assertIsNotNone(version_clarification("R-10 설정", sources))

    def test_distinct_manual_types_and_numeric_model_names_are_not_merged(self) -> None:
        """안전·운영 문서와 모델명 숫자를 버전 차이만 있는 같은 문서로 합치지 않는다."""
        cases = [
            [self.make_source(1, "safety_v1.0", ["1.0"]), self.make_source(2, "operation_v2.0", ["2.0"])],
            [self.make_source(1, "R-10 operation", ["10"]), self.make_source(2, "R-20 operation", ["20"])],
        ]
        for sources in cases:
            with self.subTest(titles=[source.title for source in sources]):
                self.assertIsNone(version_clarification("통신 설정", sources))

    def test_unknown_family_single_multi_version_manual_and_explicit_requests_do_not_block(self) -> None:
        """불명확한 문서 계열·한 문서의 복수 버전·명시 버전 요청은 자동 충돌로 단정하지 않는다."""
        sources = [self.make_source(1, "operation_v1.0", ["1.0"]), self.make_source(2, "operation_v2.0", ["2.0"])]
        self.assertIsNone(version_clarification("버전1.0 통신 설정", sources))
        self.assertIsNone(version_clarification("버전1.0과2.0 비교", sources))
        self.assertIsNone(version_clarification("설정", [self.make_source(1, "operation", ["1.0", "2.0"])]))
        for source in sources:
            source.metadata = ManualMetadata(manual_versions=source.metadata.manual_versions)
        self.assertIsNone(version_clarification("설정", sources))

    def test_conflict_decision_requires_insufficient_unique_known_source_contract(self) -> None:
        """확인 질문은 서로 다른 상충 출처를 둘 이상 동반하고 답변·재검색과 섞이지 않아야 한다."""
        base = {
            "sufficient": False, "answer": None, "source_ids": [], "next_query": None,
            "clarification": "어느 장비 버전에 적용할까요?",
            "conflict_source_ids": [str(UUID(int=1)), str(UUID(int=2))],
        }
        self.assertEqual(RAGDecision.model_validate(base).clarification, base["clarification"])
        invalid = [
            {**base, "conflict_source_ids": []},
            {**base, "conflict_source_ids": [str(UUID(int=1))]},
            {**base, "conflict_source_ids": [str(UUID(int=1)), str(UUID(int=1))]},
            {**base, "clarification": None},
            {**base, "next_query": "search again"},
            {**base, "sufficient": True, "answer": "answer", "source_ids": [str(UUID(int=1))]},
        ]
        for payload in invalid:
            with self.subTest(payload=payload), self.assertRaises(ValidationError):
                RAGDecision.model_validate(payload)
        legacy = RAGDecision.model_validate({
            "sufficient": False, "answer": None, "source_ids": [], "next_query": None,
        })
        self.assertIsNone(legacy.clarification)
        self.assertEqual(legacy.conflict_source_ids, [])


if __name__ == "__main__":
    unittest.main()
