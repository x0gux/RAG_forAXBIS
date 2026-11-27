"""검색 근거와 같은 문서·절의 앞뒤 청크를 제한된 개수만 추가한다."""

from pydantic import ValidationError
from qdrant_client import QdrantClient, models

from app.core.config import Settings, settings
from app.schemas import RankedSource, Source
from app.services import SearchServiceError


def expand_neighbors(
    ranked: list[RankedSource], client: QdrantClient, collection: str, limit: int,
    *, config: Settings = settings, excluded: set[str] | None = None,
) -> list[RankedSource]:
    """각 근거 뒤에 같은 절·장비·버전의 이웃을 붙이고 기존 근거·출처와 추가 한도를 보존한다."""
    unavailable = {str(item.source.chunk_id) for item in ranked} | (excluded or set())
    result: list[RankedSource] = []
    output_ids: set[str] = set()
    added = 0
    neighbor_limit = min(limit, config.rag_neighbor_limit)
    for anchor in ranked:
        anchor_id = str(anchor.source.chunk_id)
        if anchor_id not in output_ids:
            result.append(anchor)
            output_ids.add(anchor_id)
            if anchor.source.chunk_index is not None and config.rag_neighbor_window > 0 and added < neighbor_limit:
                query_filter = models.Filter(
                    must=[
                        models.FieldCondition(key="manual_id", match=models.MatchValue(value=str(anchor.source.manual_id))),
                        models.FieldCondition(key="chunk_index", range=models.Range(
                            gte=max(0, anchor.source.chunk_index - config.rag_neighbor_window),
                            lte=anchor.source.chunk_index + config.rag_neighbor_window,
                        )),
                    ],
                    must_not=[models.HasIdCondition(has_id=sorted(unavailable))],
                )
                neighbors = []
                offset = None
                while True:
                    points, offset = client.scroll(
                        collection_name=collection, scroll_filter=query_filter,
                        with_payload=True, with_vectors=False,
                        limit=config.rag_catalog_batch_size, offset=offset,
                    )
                    for point in points:
                        try:
                            data = {
                                field: value for field, value in (point.payload or {}).items()
                                if field in Source.model_fields and field != "chunk_id"
                            }
                            source = Source.model_validate({**data, "chunk_id": point.id})
                        except ValidationError:
                            raise SearchServiceError("인접 청크의 본문·위치·장비 정보 형식이 올바르지 않습니다.") from None
                        same_metadata = all(
                            {value.casefold() for value in getattr(source.metadata, field)}
                            == {value.casefold() for value in getattr(anchor.source.metadata, field)}
                            for field in ("manufacturers", "robot_models", "manual_versions")
                        )
                        if source.chunk_index is not None and source.section_path == anchor.source.section_path and same_metadata:
                            neighbors.append(source)
                    if offset is None:
                        break
                neighbors.sort(key=lambda source: (source.chunk_index, str(source.chunk_id)))
                for source in neighbors[:neighbor_limit - added]:
                    result.append(RankedSource(source=source, score=anchor.score))
                    source_id = str(source.chunk_id)
                    unavailable.add(source_id)
                    output_ids.add(source_id)
                    added += 1
    return result
