"""메모리 검색 저장소로 코드 식별자 검색의 일치·범위·순위와 후보 한도를 검증한다."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from qdrant_client import QdrantClient, models

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-keyword-key"}),
):
    from app.core.config import Settings
    from app.services.equipment import equipment_filter
    from app.services.keyword_search import find_keyword_points


class KeywordSearchTests(unittest.TestCase):
    """일반 단어 검색과 구분되는 식별자 검색의 정확성과 기존 검색 조건 유지를 확인한다."""

    def setUp(self) -> None:
        """작은 페이지로 조회하는 메모리 컬렉션과 미확인 장비 대상을 준비한다."""
        self.config = Settings(_env_file=None, rag_catalog_batch_size=2)
        self.client = QdrantClient(":memory:")
        self.addCleanup(self.client.close)
        self.collection = "offline-keyword-fixture"
        self.client.create_collection(
            self.collection, vectors_config=models.VectorParams(size=2, distance=models.Distance.COSINE),
        )
        self.target: dict[str, list[str]] = {"manufacturers": [], "robot_models": []}

    def add_points(self, payloads: list[dict[str, object]]) -> None:
        """테스트별 본문과 제목 경로를 고정 순서의 식별자로 저장한다."""
        self.client.upsert(self.collection, points=[
            models.PointStruct(
                id=index, vector=[1.0, 0.0], payload={"content": "", "section_path": [], **payload},
            )
            for index, payload in enumerate(payloads, start=1)
        ])

    def test_exact_identifiers_reject_prefix_suffix_and_separator_collisions(self) -> None:
        """숫자·영문·밑줄·하이픈이 붙은 다른 코드를 같은 식별자로 검색하지 않는다."""
        self.add_points([
            {"content": "P100의 통신 설정을 확인하세요."},
            {"content": "p100 = 9600"},
            {"content": "P1000 XP100 P100-A P100_A"},
            {"content": "P-100 P_100"},
        ])
        points = find_keyword_points(
            "P100을 어떻게 설정하나요?", self.target, self.client, self.collection, None, 10, config=self.config,
        )
        self.assertEqual([point.id for point in points], [1, 2])

    def test_multiple_requested_codes_rank_before_one_code_with_stable_ties(self) -> None:
        """서로 다른 요청 코드를 많이 포함한 문서를 우선하고 같은 순위는 ID로 고정한다."""
        self.add_points([
            {"content": "P100 P100 P100"},
            {"content": "P100과 e123을 함께 확인하세요."},
            {"content": "E123 P100"},
            {"content": "E123"},
        ])
        points = find_keyword_points(
            "P100과 E123의 관계", self.target, self.client, self.collection, None, 3, config=self.config,
        )
        self.assertEqual([point.id for point in points], [2, 3, 1])

    def test_section_paths_match_but_title_and_source_filename_do_not(self) -> None:
        """본문 밖에서는 제목 경로만 검색하고 파일명·문서명으로 후보 순위를 높이지 않는다."""
        self.add_points([
            {"section_path": ["오류 코드", "SRVO-001"]},
            {"source_filename": "SRVO-001.md", "title": "SRVO-001 manual"},
            {"content": "srvo-001을 복구하세요."},
        ])
        points = find_keyword_points(
            "SRVO-001 오류", self.target, self.client, self.collection, None, 10, config=self.config,
        )
        self.assertEqual([point.id for point in points], [1, 3])

    def test_equipment_and_seen_id_filters_apply_to_every_page(self) -> None:
        """장비 범위와 이미 본 출처 제외 조건을 지키며 미확인 문서는 검색 후보로 유지한다."""
        self.add_points([
            {"content": "E123", "metadata": {"manufacturers": ["Maker A"], "robot_models": ["R-10"]}},
            {"content": "E123", "metadata": {"manufacturers": ["Maker B"], "robot_models": ["R-10"]}},
            {"content": "E123", "metadata": {"manufacturers": ["Maker A"], "robot_models": ["R-100"]}},
            {"content": "E123"},
            {"content": "E123", "metadata": {"manufacturers": [], "robot_models": []}},
        ])
        target = {"manufacturers": ["Maker A"], "robot_models": ["R-10"]}
        query_filter = models.Filter(
            must=[equipment_filter(target)], must_not=[models.HasIdCondition(has_id=[1])],
        )
        with patch.object(self.client, "scroll", wraps=self.client.scroll) as scroll:
            points = find_keyword_points(
                "Maker A R-10의 E123", target, self.client, self.collection, query_filter, 10, config=self.config,
            )
        self.assertEqual([point.id for point in points], [4, 5])
        self.assertTrue(all(call.kwargs["scroll_filter"] == query_filter for call in scroll.call_args_list))

    def test_registered_multiword_equipment_names_are_not_code_queries(self) -> None:
        """인식한 복합 제조사·모델명의 일부를 오류 코드나 파라미터로 다시 검색하지 않는다."""
        client = MagicMock()
        target = {"manufacturers": ["Robotics 2025"], "robot_models": ["Robot R-10", "R 100/10"]}
        points = find_keyword_points(
            "robotics 2025의 ROBOT R-10과 R 100/10 설정", target, client, self.collection, None, 10,
            config=self.config,
        )
        self.assertEqual(points, [])
        client.scroll.assert_not_called()

    def test_query_without_identifiers_skips_storage(self) -> None:
        """일반 단어와 순수 숫자만 있는 질문에는 식별자 검색 저장소를 조회하지 않는다."""
        client = MagicMock()
        points = find_keyword_points(
            "통신 속도 9600 설정 방법과 버전 2.1", self.target, client, self.collection, None, 10,
            config=self.config,
        )
        self.assertEqual(points, [])
        client.scroll.assert_not_called()

    def test_pagination_reads_all_candidates_and_respects_result_limit(self) -> None:
        """후속 페이지의 더 좋은 코드 일치를 확인한 뒤 최종 후보 수를 제한한다."""
        self.add_points([
            {"content": "ERR_CODE_123"}, {"content": "P100"}, {"content": "No requested code"},
            {"content": "ERR_CODE_123 P100"}, {"content": "ERR_CODE_123"},
        ])
        with patch.object(self.client, "scroll", wraps=self.client.scroll) as scroll:
            points = find_keyword_points(
                "err_code_123과 p100 확인", self.target, self.client, self.collection, None, 2, config=self.config,
            )
        self.assertEqual([point.id for point in points], [4, 1])
        self.assertEqual([call.kwargs["offset"] for call in scroll.call_args_list], [None, 3, 5])
        self.assertTrue(all(call.kwargs["limit"] == 2 for call in scroll.call_args_list))
        self.assertTrue(all(call.kwargs["with_vectors"] is False for call in scroll.call_args_list))

    def test_dictionary_synonyms_bridge_vocabulary_gap(self) -> None:
        """사용자 표현(SafePLC)이 사전을 통해 매뉴얼 용어(safety PLC)로 확장되어 본문을 찾는다."""
        self.add_points([
            {"content": "Ensure that the correct type of safety PLC for the KMP is selected."},
            {"content": "무관한 본문입니다."},
        ])
        question = "SafePLC에 걸려서 멈춰요"
        with tempfile.TemporaryDirectory(prefix="llmrag-terms-") as directory:
            missing = Settings(
                _env_file=None, rag_catalog_batch_size=2,
                query_terms_path=str(Path(directory) / "missing.json"),
            )
            self.assertEqual(find_keyword_points(
                question, self.target, self.client, self.collection, None, 10, config=missing,
            ), [])
            dictionary = Path(directory) / "terms.json"
            dictionary.write_text('{"safeplc": ["safety PLC"]}', encoding="utf-8")
            config = Settings(_env_file=None, rag_catalog_batch_size=2, query_terms_path=str(dictionary))
            points = find_keyword_points(
                question, self.target, self.client, self.collection, None, 10, config=config,
            )
        self.assertEqual([point.id for point in points], [1])


if __name__ == "__main__":
    unittest.main()
