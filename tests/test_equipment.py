"""실제 메모리 검색 저장소로 장비 식별·경계 일치·검색 조건을 검증한다."""

import os
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

from qdrant_client import QdrantClient, models

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-equipment-key"}),
):
    from app.core.config import Settings
    from app.services import SearchServiceError
    from app.services.equipment import equipment_filter, identify_equipment


class EquipmentIdentificationTests(unittest.TestCase):
    """등록된 메타데이터만 사용한 질문 장비 식별과 미확인 자료 보존을 확인한다."""

    def setUp(self) -> None:
        """페이지를 작게 나눈 메모리 컬렉션과 가짜 실행 설정을 준비한다."""
        self.config = Settings(_env_file=None, rag_catalog_batch_size=2)
        self.client = QdrantClient(":memory:")
        self.addCleanup(self.client.close)
        self.collection = "offline-equipment-fixture"
        self.client.create_collection(
            self.collection, vectors_config=models.VectorParams(size=2, distance=models.Distance.COSINE),
        )
        self.payloads = [
            {"metadata": {"manufacturers": ["Offline Robotics"], "robot_models": ["R-10"], "manual_versions": ["2.1"]}},
            {"metadata": {"manufacturers": ["Offline Robotics"], "robot_models": ["R-100"]}},
            {"metadata": {"manufacturers": ["Other Robotics"], "robot_models": ["R-10"]}},
            {"metadata": {"manufacturers": [], "robot_models": []}},
            {"title": "Legacy manual without metadata"},
            {"metadata": {"manufacturers": ["Offline Robotics"], "robot_models": []}},
            {"metadata": {"manufacturers": [], "robot_models": ["R-100"]}},
        ]
        self.client.upsert(
            self.collection,
            points=[
                models.PointStruct(id=index, vector=[1.0, 0.0], payload=payload)
                for index, payload in enumerate(self.payloads, start=1)
            ],
        )

    def test_identification_scans_every_page_and_matches_question_case_insensitively(self) -> None:
        """여러 페이지의 메타데이터를 읽고 대소문자와 한국어 조사에 관계없이 장비를 식별한다."""
        with patch.object(self.client, "scroll", wraps=self.client.scroll) as scroll:
            target = identify_equipment(
                "offline robotics의 r-10에서 통신 설정을 알려줘. 매뉴얼 2.1 기준입니다.",
                self.client, self.collection, config=self.config,
            )
        self.assertEqual(target, {
            "manufacturers": ["Offline Robotics"], "robot_models": ["R-10"],
        })
        self.assertEqual(scroll.call_count, 4)
        self.assertEqual([call.kwargs["offset"] for call in scroll.call_args_list], [None, 3, 5, 7])
        self.assertTrue(all(call.kwargs["limit"] == 2 for call in scroll.call_args_list))
        self.assertTrue(all(call.kwargs["with_payload"] == ["metadata"] for call in scroll.call_args_list))
        self.assertTrue(all(call.kwargs["with_vectors"] is False for call in scroll.call_args_list))

    def test_model_boundaries_prevent_identifier_prefix_collisions(self) -> None:
        """등록 모델의 숫자·영문 접두 일치가 다른 장비를 선택하지 않는지 확인한다."""
        for question, expected in (
            ("R-100을 설정하려면?", ["R-100"]),
            ("R-10의 통신 설정", ["R-10"]),
            ("XR-10과 R-10A의 설정", []),
        ):
            with self.subTest(question=question):
                target = identify_equipment(question, self.client, self.collection, config=self.config)
                self.assertEqual(target["robot_models"], expected)

    def test_unknown_names_and_version_mentions_are_not_inferred(self) -> None:
        """등록되지 않은 장비명과 버전 숫자만으로 제조사·모델·버전을 추측하지 않는다."""
        target = identify_equipment(
            "Unknown Robotics의 Z-900 매뉴얼 2.1 통신 설정", self.client, self.collection, config=self.config,
        )
        self.assertEqual(target, {"manufacturers": [], "robot_models": []})
        self.assertIsNone(equipment_filter(target))

    def test_invalid_stored_metadata_and_scroll_errors_are_not_hidden(self) -> None:
        """깨진 저장 정보와 조회 실패를 미확인 장비로 바꾸지 않고 호출자에게 전달한다."""
        client = MagicMock()
        client.scroll.return_value = ([SimpleNamespace(payload={"metadata": {"robot_models": [""]}})], None)
        with self.assertRaises(SearchServiceError) as raised:
            identify_equipment("R-10", client, self.collection, config=self.config)
        self.assertTrue(raised.exception.__suppress_context__)
        self.assertIsNone(raised.exception.__cause__)
        client.scroll.side_effect = RuntimeError("offline catalog failure")
        with self.assertRaisesRegex(RuntimeError, "offline catalog failure"):
            identify_equipment("R-10", client, self.collection, config=self.config)

    def test_filter_requires_each_known_field_and_preserves_unknown_metadata(self) -> None:
        """제조사·모델을 함께 제한하고 빈 목록과 이전 형식의 출처는 후보로 보존한다."""
        target = {"manufacturers": ["Offline Robotics"], "robot_models": ["R-10"]}
        points, _ = self.client.scroll(
            collection_name=self.collection,
            scroll_filter=equipment_filter(target),
            limit=len(self.payloads),
        )
        self.assertEqual({point.id for point in points}, {1, 4, 5, 6})

    def test_model_only_filter_does_not_require_a_manufacturer(self) -> None:
        """모델만 식별한 질문에는 제조사 조건을 임의로 추가하지 않는다."""
        target = {"manufacturers": [], "robot_models": ["R-10"]}
        points, _ = self.client.scroll(
            collection_name=self.collection,
            scroll_filter=equipment_filter(target),
            limit=len(self.payloads),
        )
        self.assertEqual({point.id for point in points}, {1, 3, 4, 5, 6})

    def test_stored_case_variants_are_retained_in_search_conditions(self) -> None:
        """같은 장비의 저장 표기가 달라도 실제 표기를 모두 유지하여 검색에서 누락하지 않는다."""
        self.client.upsert(self.collection, points=[models.PointStruct(
            id=8, vector=[1.0, 0.0], payload={
                "metadata": {"manufacturers": ["OFFLINE ROBOTICS"], "robot_models": ["r-10"]},
            },
        )])
        target = identify_equipment("offline robotics r-10 설정", self.client, self.collection, config=self.config)
        self.assertEqual(target, {
            "manufacturers": ["Offline Robotics", "OFFLINE ROBOTICS"], "robot_models": ["R-10", "r-10"],
        })
        points, _ = self.client.scroll(
            collection_name=self.collection, scroll_filter=equipment_filter(target), limit=10,
        )
        self.assertEqual({point.id for point in points}, {1, 4, 5, 6, 8})


if __name__ == "__main__":
    unittest.main()
