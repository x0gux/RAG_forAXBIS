"""명시한 매뉴얼 버전으로 검색을 제한하고 같은 계열 문서의 버전 모호성을 확인한다."""

import re

from pydantic import ValidationError
from qdrant_client import QdrantClient, models

from app.core.config import Settings, settings
from app.schemas import ManualMetadata, QuestionResponse, Source
from app.services import SearchServiceError

VERSION_MARKER = (
    r"(?:(?:manual[\s_-]*(?:version|revision)|document[\s_-]*(?:version|revision)|version|revision|rev|ver)(?![A-Za-z])"
    r"|매뉴얼[\s_-]*버전|문서[\s_-]*버전|버전|개정(?:판|번호)?|매뉴얼|v(?=[0-9]))"
)
VERSION_VALUE = r"[A-Za-z0-9]+(?:[._-][A-Za-z0-9]+)*"
VERSION_PATTERN = re.compile(
    rf"(?<![A-Za-z0-9])(?P<marker>{VERSION_MARKER})[\s.:=_-]*(?P<value>{VERSION_VALUE})(?![A-Za-z0-9._-])",
    re.IGNORECASE,
)


def _version_key(value: str) -> str:
    """버전 번호의 구분자와 앞자리 숫자는 보존하고 명시적인 버전 접두 표기만 제거한다."""
    return re.sub(rf"^{VERSION_MARKER}[\s.:=_-]*", "", value, count=1, flags=re.IGNORECASE).casefold()


def _requested_versions(question: str, versions: list[str], equipment: list[str]) -> tuple[list[str], bool]:
    """장비 표기를 제외한 명시 버전과 비교 목록을 읽고 저장된 버전 표기를 그대로 선택한다."""
    version_question = question
    for name in sorted(equipment, key=len, reverse=True):
        version_question = re.sub(
            rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", " ", version_question,
            flags=re.IGNORECASE,
        )
    component_marker = r"(?:(?:version|revision|rev|ver)(?![A-Za-z])|버전|개정(?:판|번호)?)"
    version_question = re.sub(
        rf"(?<![A-Za-z0-9])(?:firmware|software|펌웨어|소프트웨어)\s*{component_marker}[\s.:=_-]*{VERSION_VALUE}(?![A-Za-z0-9._-])",
        " ", version_question, flags=re.IGNORECASE,
    )
    requested = set()
    for match in VERSION_PATTERN.finditer(version_question):
        value = match.group("value")
        if match.group("marker") == "매뉴얼" and not re.match(r"(?:v|rev\.?)?[0-9]", value, re.IGNORECASE):
            continue
        requested.add(_version_key(value))
        tail = version_question[match.end():]
        while (continuation := re.match(
            rf"\s*(?:[,/]|및|과|와|and\b|vs\.?|versus\b)\s*(?:{VERSION_MARKER}[\s.:=_-]*)?({VERSION_VALUE})(?![A-Za-z0-9._-])",
            tail, re.IGNORECASE,
        )) is not None:
            requested.add(_version_key(continuation.group(1)))
            tail = tail[continuation.end():]
    for version in versions:
        # 단위·설정값으로 쓰는 맨 숫자와 단일 개정 문자는 버전으로 추측하지 않는다.
        qualified_literal = not re.fullmatch(r"[0-9]+(?:[._-][0-9]+)*|[A-Za-z]", version)
        if qualified_literal and re.search(
            rf"(?<![A-Za-z0-9._-]){re.escape(version)}(?![A-Za-z0-9._-])", version_question, re.IGNORECASE,
        ):
            requested.add(_version_key(version))
    selected = [version for version in versions if _version_key(version) in requested]
    return selected, bool(requested)


def version_filter(
    question: str, client: QdrantClient, collection: str, equipment_scope: models.Filter | None,
    *, config: Settings = settings,
) -> models.Filter | None:
    """장비 범위의 버전 목록에서 명시한 버전만 허용하고 버전 미확인 문서는 남긴다."""
    versions = []
    equipment = []
    offset = None
    while True:
        points, offset = client.scroll(
            collection_name=collection, scroll_filter=equipment_scope,
            with_payload=["metadata"], with_vectors=False,
            limit=config.rag_catalog_batch_size, offset=offset,
        )
        for point in points:
            try:
                metadata = ManualMetadata.model_validate((point.payload or {}).get("metadata", {}))
            except ValidationError:
                raise SearchServiceError("저장된 매뉴얼 버전 정보 형식이 올바르지 않습니다.") from None
            for version in metadata.manual_versions:
                if version not in versions:
                    versions.append(version)
            equipment.extend([*metadata.manufacturers, *metadata.robot_models])
        if offset is None:
            break
    selected, explicit = _requested_versions(question, versions, equipment)
    result = None
    if explicit:
        conditions = [models.IsEmptyCondition(is_empty=models.PayloadField(key="metadata.manual_versions"))]
        if selected:
            conditions.insert(0, models.FieldCondition(
                key="metadata.manual_versions", match=models.MatchAny(any=selected),
            ))
        result = models.Filter(should=conditions)
    return result


def _family_title(source: Source) -> str:
    """알려진 장비 표기는 보존하고 문서명의 명시 버전 꼬리·키 구간만 제거한다."""
    title = source.title.casefold().strip()
    equipment = [*source.metadata.manufacturers, *source.metadata.robot_models]
    for version in sorted(source.metadata.manual_versions, key=len, reverse=True):
        key = re.escape(_version_key(version))
        pattern = rf"(?:^|[\s_-]+){VERSION_MARKER}[\s.:=_-]*{key}(?=$|__)"
        for match in reversed(list(re.finditer(pattern, title, re.IGNORECASE))):
            protected = [
                span.span() for name in equipment for span in re.finditer(re.escape(name.casefold()), title)
            ]
            if not any(match.start() < end and match.end() > start for start, end in protected):
                title = title[:match.start()] + title[match.end():]
    return re.sub(r"[\s_=-]+", " ", title).strip(" ._-=")


def version_clarification(question: str, sources: list[Source]) -> QuestionResponse | None:
    """같은 장비·문서 계열의 서로 다른 문서 버전이 모호할 때 실제 출처와 확인 질문을 반환한다."""
    versions = [version for source in sources for version in source.metadata.manual_versions]
    equipment = [name for source in sources for name in [*source.metadata.manufacturers, *source.metadata.robot_models]]
    _, explicit = _requested_versions(question, versions, equipment)
    result = None
    if not explicit:
        families: dict[tuple[str, tuple[str, ...], tuple[str, ...]], list[Source]] = {}
        for source in sources:
            title = _family_title(source)
            if title and source.metadata.manual_versions and (source.metadata.manufacturers or source.metadata.robot_models):
                family = (
                    title,
                    tuple(sorted({name.casefold() for name in source.metadata.manufacturers})),
                    tuple(sorted({name.casefold() for name in source.metadata.robot_models})),
                )
                families.setdefault(family, []).append(source)
        for family_sources in families.values():
            documents = {source.manual_id for source in family_sources}
            version_sets = {
                tuple(sorted({_version_key(version) for version in source.metadata.manual_versions}))
                for source in family_sources
            }
            if len(documents) > 1 and len(version_sets) > 1:
                unique_sources = {str(source.chunk_id): source for source in family_sources}
                labels = sorted({version for source in family_sources for version in source.metadata.manual_versions})
                result = QuestionResponse(
                    answer=f"같은 매뉴얼의 서로 다른 버전({', '.join(labels)})이 검색되었습니다. 적용할 매뉴얼 버전을 알려 주세요.",
                    answer_mode="manual", sources=list(unique_sources.values()),
                )
                break
    return result
