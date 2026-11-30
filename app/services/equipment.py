"""등록 문서의 메타데이터로 질문의 장비를 식별하고 검색 조건을 구성한다."""

import re

from pydantic import ValidationError
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

from app.core.config import Settings, settings
from app.schemas import EquipmentCatalogResponse, ManualMetadata
from app.services import SearchServiceError
from app.services.indexing import active_collection


def _collect_metadata(
    client: QdrantClient, collection: str, *, config: Settings = settings,
) -> dict[str, list[str]]:
    """검색 색인의 모든 청크를 페이징으로 읽어 등록된 제조사·모델 표기를 모은다."""
    catalog: dict[str, list[str]] = {"manufacturers": [], "robot_models": []}
    offset = None
    while True:
        points, offset = client.scroll(
            collection_name=collection,
            with_payload=["metadata"],
            with_vectors=False,
            limit=config.rag_catalog_batch_size,
            offset=offset,
        )
        for point in points:
            try:
                metadata = ManualMetadata.model_validate((point.payload or {}).get("metadata", {}))
            except ValidationError:
                raise SearchServiceError("저장된 장비 메타데이터 형식이 올바르지 않습니다.") from None
            for field, values in catalog.items():
                for value in getattr(metadata, field):
                    if value not in values:
                        values.append(value)
        if offset is None:
            break
    return catalog


def identify_equipment(
    question: str, client: QdrantClient, collection: str, *, config: Settings = settings,
) -> dict[str, list[str]]:
    """등록된 제조사·모델 표기를 모두 확인하고 질문에 명시된 장비 정보만 반환한다."""
    catalog = _collect_metadata(client, collection, config=config)
    matched = {}
    for field, values in catalog.items():
        # 영문·숫자 식별자의 일부는 제외하면서 뒤에 붙는 한국어 조사는 허용한다.
        matched[field] = [
            value for value in values
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(value)}(?![A-Za-z0-9])", question, re.IGNORECASE)
        ]
    return matched


def equipment_filter(target: dict[str, list[str]]) -> models.Filter | None:
    """식별한 제조사·모델과 일치하거나 해당 정보가 없는 문서를 검색 조건에 포함한다."""
    conditions = []
    for field in ("manufacturers", "robot_models"):
        values = target[field]
        if values:
            key = f"metadata.{field}"
            conditions.append(models.Filter(should=[
                models.FieldCondition(key=key, match=models.MatchAny(any=values)),
                models.IsEmptyCondition(is_empty=models.PayloadField(key=key)),
            ]))
    result = models.Filter(must=conditions) if conditions else None
    return result


def list_equipment(*, config: Settings = settings) -> EquipmentCatalogResponse:
    """게시된 검색 세대의 메타데이터에서 제조사·로봇 모델 카탈로그를 수집한다."""
    collection = active_collection(config=config)
    if collection is None:
        # 아직 색인을 만든 적이 없으면 등록 장비가 없는 것과 같다.
        return EquipmentCatalogResponse()
    client = QdrantClient(
        url=str(config.qdrant_url),
        api_key=config.qdrant_api_key.get_secret_value() if config.qdrant_api_key else None,
        timeout=config.qdrant_timeout,
    )
    try:
        if not client.collection_exists(collection_name=collection):
            return EquipmentCatalogResponse()
        catalog = _collect_metadata(client, collection, config=config)
    except (UnexpectedResponse, ResponseHandlingException):
        raise SearchServiceError("Qdrant 검색에 실패했습니다. 연결 설정과 컬렉션을 확인해 주세요.") from None
    finally:
        client.close()
    return EquipmentCatalogResponse(**catalog)
