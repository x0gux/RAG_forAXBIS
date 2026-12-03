"""사용자 질문의 용어를 매뉴얼 쪽 표현으로 확장해 어휘 간극으로 인한 검색 누락을 줄인다."""

import logging
import threading
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from app.core.config import Settings, settings

logger = logging.getLogger(__name__)

TERMS_ADAPTER = TypeAdapter(dict[str, list[str]])
_CACHE: dict[str, tuple[float, dict[str, list[str]]]] = {}
_CACHE_LOCK = threading.Lock()


def load_query_terms(*, config: Settings = settings) -> dict[str, list[str]]:
    """용어 사전 파일을 읽고 변경 시 다시 읽어 소문자 키 매핑으로 반환한다."""
    path = Path(config.query_terms_path)
    try:
        modified = path.stat().st_mtime
    except OSError:
        return {}
    with _CACHE_LOCK:
        cached = _CACHE.get(str(path))
        if cached is not None and cached[0] == modified:
            return cached[1]
    try:
        terms = {
            key.casefold(): values
            for key, values in TERMS_ADAPTER.validate_json(path.read_bytes()).items()
        }
    except (OSError, ValidationError, ValueError):
        # 사전은 선택적 검색 보조 장치이므로 형식 오류는 경고하고 확장 없이 진행한다.
        logger.warning("용어 사전 파일을 읽거나 검증하지 못했습니다: %s", path)
        return {}
    with _CACHE_LOCK:
        _CACHE[str(path)] = (modified, terms)
    return terms


def matched_synonyms(question: str, terms: dict[str, list[str]]) -> list[str]:
    """질문에 등장한 사전 키의 문서 쪽 동의어를 순서를 보존해 모은다."""
    casefolded = question.casefold()
    synonyms: list[str] = []
    for key, values in terms.items():
        if not key or key not in casefolded:
            continue
        for value in values:
            # 질문에 이미 같은 표현이 있으면 덧붙이지 않고, 같은 동의어도 한 번만 넣는다.
            if value and value.casefold() not in casefolded and value not in synonyms:
                synonyms.append(value)
    return synonyms


def expand_question(question: str, synonyms: list[str]) -> str:
    """확장 동의어를 덧붙인 밀집 검색용 질의 문자열을 만든다."""
    return f"{question} {' '.join(synonyms)}".strip() if synonyms else question


def expanded_query(question: str, *, config: Settings = settings) -> str:
    """사전을 읽어 질문에 매핑 용어를 덧붙인 검색 질의를 반환한다."""
    return expand_question(question, matched_synonyms(question, load_query_terms(config=config)))
