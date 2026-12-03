"""용어 사전 로드·동의어 매칭·질의 확장을 검증한다."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from app.services import query_expansion


class QueryExpansionTests(unittest.TestCase):
    """사전 파일 상태와 질문 용어에 따른 확장 분기를 확인한다."""

    def setUp(self) -> None:
        """임시 폴더와 그 안의 사전 경로를 가진 설정을 준비한다."""
        directory = tempfile.TemporaryDirectory(prefix="llmrag-terms-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.config = Mock()
        self.config.query_terms_path = str(self.root / "terms.json")

    def write_terms(self, payload: str) -> None:
        """테스트용 사전 파일을 임시 폴더에 기록한다."""
        (self.root / "terms.json").write_text(payload, encoding="utf-8")

    def test_missing_file_expands_to_question_only(self) -> None:
        """사전 파일이 없으면 확장 없이 원래 질의를 반환한다."""
        self.assertEqual(query_expansion.expanded_query("SafePLC 걸림", config=self.config), "SafePLC 걸림")

    def test_loads_casefolded_terms_and_expands(self) -> None:
        """키는 소문자로 정규화하고 질문에 등장한 키의 동의어를 덧붙인다."""
        self.write_terms(json.dumps({"SafePLC": ["safety PLC", "SICK PLC"]}))
        result = query_expansion.expanded_query("SafePLC에 걸렸어", config=self.config)
        self.assertEqual(result, "SafePLC에 걸렸어 safety PLC SICK PLC")

    def test_malformed_json_expands_to_question_only(self) -> None:
        """형식이 깨진 사전은 확장을 끄고 진행한다 (선택적 보조 장치)."""
        self.write_terms("{broken json")
        self.assertEqual(query_expansion.expanded_query("SafePLC 걸림", config=self.config), "SafePLC 걸림")

    def test_matched_synonyms_deduplicates_and_skips_known_terms(self) -> None:
        """동의어 중복은 제거하고 질문에 이미 있는 표현은 덧붙이지 않는다."""
        terms = {"kmp600p": ["KMP 600P", "KMP 600P"], "safeplc": ["safety PLC"]}
        self.assertEqual(query_expansion.matched_synonyms("kmp600p KMP 600P 사양", terms), [])
        self.assertEqual(query_expansion.matched_synonyms("kmp600p SafePLC 사양", terms), ["KMP 600P", "safety PLC"])

    def test_matched_synonyms_requires_key_occurrence(self) -> None:
        """사전 키가 질문에 없으면 아무 동의어도 반환하지 않는다."""
        terms = {"safeplc": ["safety PLC"]}
        self.assertEqual(query_expansion.matched_synonyms("P100 통신 설정", terms), [])

    def test_modified_dictionary_is_reloaded(self) -> None:
        """사전 파일이 바뀌면 다시 읽어 새 매핑을 반영한다."""
        self.write_terms(json.dumps({"safeplc": ["safety PLC"]}))
        first = query_expansion.load_query_terms(config=self.config)
        self.write_terms(json.dumps({"safeplc": ["safety controller"]}))
        second = query_expansion.load_query_terms(config=self.config)
        self.assertEqual(first["safeplc"], ["safety PLC"])
        self.assertEqual(second["safeplc"], ["safety controller"])

    def test_cache_failure_is_reported_and_retried_on_change(self) -> None:
        """읽기 실패는 경고로 남기고 파일이 갱신되면 다시 읽는다."""
        self.write_terms(json.dumps({"safeplc": ["safety PLC"]}))
        with patch.object(query_expansion.logger, "warning") as warning:
            with patch.object(Path, "read_bytes", side_effect=OSError("locked")):
                self.assertEqual(query_expansion.load_query_terms(config=self.config), {})
            warning.assert_called_once()
        self.write_terms(json.dumps({"safeplc": ["safety controller"]}))
        self.assertEqual(
            query_expansion.load_query_terms(config=self.config)["safeplc"], ["safety controller"],
        )
