"""등록 청크에서 오류 코드·파라미터 식별자를 정확히 찾는 제한된 어휘 검색을 수행한다."""

import re

from qdrant_client import QdrantClient, models

from app.core.config import Settings, settings
from app.services import SearchServiceError
from app.services.query_expansion import load_query_terms, matched_synonyms

IDENTIFIER_PATTERN = re.compile(r"(?<![A-Za-z0-9_-])[A-Za-z0-9]+(?:[_-][A-Za-z0-9]+)*(?![A-Za-z0-9_-])")


def find_keyword_points(
    question: str, target: dict[str, list[str]], client: QdrantClient, collection: str,
    query_filter: models.Filter | None, limit: int, *, config: Settings = settings,
) -> list[models.Record]:
    """장비명을 제외한 영문·숫자 식별자를 본문·제목 경로에서 찾으며 일반 BM25 검색은 수행하지 않는다."""
    code_question = question
    equipment_names = [name for field in ("manufacturers", "robot_models") for name in target[field]]
    for name in sorted(equipment_names, key=len, reverse=True):
        code_question = re.sub(
            rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", " ", code_question,
            flags=re.IGNORECASE,
        )
    identifiers = {
        value.casefold() for value in IDENTIFIER_PATTERN.findall(code_question)
        if any(character.isdigit() for character in value) and any(character.isalpha() for character in value)
    }
    # 사용자 표현을 매뉴얼 쪽 용어로 확장해 어휘 간극으로 인한 누락을 줄인다.
    synonyms = matched_synonyms(question, load_query_terms(config=config))
    matched_points: list[tuple[int, str, models.Record]] = []
    if identifiers or synonyms:
        # 코드의 접두 일치나 구분자 차이가 다른 파라미터로 잘못 취급되지 않도록 경계를 제한한다.
        patterns = [
            re.compile(rf"(?<![A-Za-z0-9_-]){re.escape(value)}(?![A-Za-z0-9_-])", re.IGNORECASE)
            for value in identifiers
        ]
        patterns.extend(
            re.compile(rf"(?<![A-Za-z0-9_-]){re.escape(synonym)}(?![A-Za-z0-9_-])", re.IGNORECASE)
            for synonym in synonyms
        )
        offset = None
        while True:
            points, offset = client.scroll(
                collection_name=collection,
                scroll_filter=query_filter,
                with_payload=True,
                with_vectors=False,
                limit=config.rag_catalog_batch_size,
                offset=offset,
            )
            for point in points:
                payload = point.payload or {}
                try:
                    text = "\n".join([payload.get("content", ""), *payload.get("section_path", [])])
                except TypeError:
                    raise SearchServiceError("검색 문서의 본문·제목 경로 형식이 잘못되었습니다.") from None
                matches = sum(pattern.search(text) is not None for pattern in patterns)
                if matches:
                    matched_points.append((matches, str(point.id), point))
            if offset is None:
                break
    matched_points.sort(key=lambda item: (-item[0], item[1]))
    return [point for _, _, point in matched_points[:limit]]
