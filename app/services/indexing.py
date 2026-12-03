"""PostgreSQL 원본을 기준으로 검색 색인의 지문·누락·세대 전환을 확인한다."""

import hashlib
import json
from contextlib import nullcontext
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

import httpx
import psycopg
from psycopg.types.json import Jsonb
from pydantic import ValidationError
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

from app.core.config import Settings, settings
from app.schemas import ManualChunk, ManualCreateRequest
from app.services import ManualInputError, PipelineNotImplementedError, SearchServiceError
from app.services.manual_metadata import extract_manual_metadata
from app.services.markdown import split_markdown
from app.services.search_models import search_models

INDEX_FORMAT = "markdown-metadata-cls-normalized-v3"


def index_key(config: Settings) -> str:
    """설정한 Qdrant 서버와 논리 컬렉션을 함께 식별하는 상태 키를 만든다."""
    return f"{config.qdrant_url}|{config.qdrant_collection}"


def index_signature(config: Settings) -> str:
    """임베딩 모델·해당 revision·분할·벡터 계약만 정렬된 지문으로 만든다."""
    model_path = Path(config.embedding_model).resolve()
    revisions = {
        name: revision for name, revision in config.model_revisions.items()
        if (Path(config.models_directory) / name).resolve() == model_path
    }
    values = {
        "format": INDEX_FORMAT,
        "embedding_model": str(model_path),
        "model_revisions": revisions,
        "embedding_max_length": config.embedding_max_length,
        "manual_chunk_max_characters": config.manual_chunk_max_characters,
        "manual_table_max_characters": config.manual_table_max_characters,
        "qdrant_vector_size": config.qdrant_vector_size,
        "qdrant_distance": config.qdrant_distance,
    }
    return hashlib.sha256(json.dumps(values, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _upsert_chunks(
    client: QdrantClient, collection: str, chunks: list[ManualChunk],
) -> None:
    """정규 청크를 자르지 않고 배치 추론한 뒤 색인 완료와 실제 UUID 보관을 확인한다."""
    vectors = search_models.embed_many([chunk.content for chunk in chunks], truncate=False)
    points = [
        models.PointStruct(
            id=str(chunk.chunk_id), vector=vector,
            payload=chunk.model_dump(mode="json"),
        )
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]
    indexed = client.upsert(collection_name=collection, points=points, wait=True)
    if indexed.status != models.UpdateStatus.COMPLETED:
        raise SearchServiceError("검색 색인 완료를 확인하지 못했습니다.")
    ids = [str(chunk.chunk_id) for chunk in chunks]
    stored = client.retrieve(collection_name=collection, ids=ids, with_payload=False, with_vectors=False)
    if {str(point.id) for point in stored} != set(ids):
        raise SearchServiceError("검색 색인의 청크 보관을 확인하지 못했습니다.")


def _rebuild_index(
    connection: psycopg.Connection, client: QdrantClient, documents: list[tuple], config: Settings,
) -> str:
    """검증한 원본으로 새 파일·컬렉션을 만들고 벡터 확인 후 SQL의 청크·파일 포인터를 교체한다."""
    generation = uuid4().hex
    collection = f"{config.qdrant_collection}__{generation}"
    client.create_collection(
        collection_name=collection,
        vectors_config=models.VectorParams(size=config.qdrant_vector_size, distance=models.Distance(config.qdrant_distance)),
    )
    staged: list[tuple[UUID, str, list[ManualChunk]]] = []
    total = 0
    for manual_id, title, filename, document_hash in documents:
        directory = Path(config.manuals_directory) / str(manual_id)
        original = (directory / "source.md").read_bytes()
        if hashlib.sha256(original).hexdigest() != document_hash:
            raise SearchServiceError("보관한 매뉴얼 원본의 지문이 저장 기록과 일치하지 않습니다.")
        payload = ManualCreateRequest(title=title, filename=filename, markdown=original)
        metadata = extract_manual_metadata(payload)
        chunks = split_markdown(
            payload, manual_id, config=config, token_counter=search_models.count_embedding_tokens,
        )
        for chunk in chunks:
            chunk.metadata = metadata
        jsonl_name = f"chunks.{generation}.jsonl"
        with (directory / jsonl_name).open("x", encoding="utf-8", newline="\n") as stream:
            for chunk in chunks:
                stream.write(chunk.model_dump_json() + "\n")
        for start in range(0, len(chunks), config.manual_index_batch_size):
            _upsert_chunks(client, collection, chunks[start:start + config.manual_index_batch_size])
        staged.append((manual_id, f"{manual_id}/{jsonl_name}", chunks))
        total += len(chunks)
    if client.count(collection_name=collection, exact=True).count != total:
        raise SearchServiceError("재구성한 검색 색인의 청크 수가 원본 처리 결과와 일치하지 않습니다.")

    # 새 세대의 보관 확인이 끝난 뒤에만 SQL 포인터를 바꾸며 기존 컬렉션·JSONL은 보존한다.
    for manual_id, jsonl_path, chunks in staged:
        connection.execute("DELETE FROM manual_chunks WHERE manual_id = %s", (manual_id,))
        with connection.cursor() as cursor:
            cursor.executemany(
                """INSERT INTO manual_chunks (chunk_id, manual_id, chunk_index, payload)
                   VALUES (%s, %s, %s, %s)""",
                [
                    (chunk.chunk_id, chunk.manual_id, chunk.chunk_index, Jsonb(chunk.model_dump(mode="json")))
                    for chunk in chunks
                ],
            )
        connection.execute(
            "UPDATE manual_documents SET index_jsonl_path = %s WHERE manual_id = %s",
            (jsonl_path, manual_id),
        )
    return collection


def _repair_index(
    connection: psycopg.Connection, client: QdrantClient, collection: str, documents: list[tuple], config: Settings,
) -> None:
    """커밋된 정규 청크를 배치로 읽어 같은 UUID가 없는 벡터만 복구한다."""
    seen_manuals = set()
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT chunk_id, manual_id, chunk_index, payload FROM manual_chunks ORDER BY manual_id, chunk_index",
        )
        while rows := cursor.fetchmany(config.manual_index_batch_size):
            chunks = []
            for chunk_id, manual_id, chunk_index, payload in rows:
                chunk = ManualChunk.model_validate(payload)
                if (chunk.chunk_id, chunk.manual_id, chunk.chunk_index) != (chunk_id, manual_id, chunk_index):
                    raise SearchServiceError("정규 청크의 식별자와 저장 기록이 일치하지 않습니다.")
                chunks.append(chunk)
                seen_manuals.add(str(chunk.manual_id))
            ids = [str(chunk.chunk_id) for chunk in chunks]
            stored = client.retrieve(collection_name=collection, ids=ids, with_payload=False, with_vectors=False)
            present = {str(point.id) for point in stored}
            missing = [chunk for chunk in chunks if str(chunk.chunk_id) not in present]
            if missing:
                _upsert_chunks(client, collection, missing)
    if seen_manuals != {str(document[0]) for document in documents}:
        raise SearchServiceError("등록된 매뉴얼과 정규 청크 보관 기록이 일치하지 않습니다.")


def ensure_index(
    client: QdrantClient, *, config: Settings = settings, connection: psycopg.Connection | None = None,
    force: bool = False,
) -> tuple[str, list[str]]:
    """공통 DB 잠금으로 색인을 확인하고 강제 점검은 간격을 생략하여 게시된 세대·문서를 반환한다."""
    if connection is None and config.database_password is None:
        raise SearchServiceError("검색 색인 점검에 필요한 DATABASE_PASSWORD를 .env에 설정해 주세요.")
    try:
        database = nullcontext(connection) if connection is not None else psycopg.connect(
            config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
        )
        with database as active_connection:
            collection_key = index_key(config)
            active_connection.execute(
                "SELECT set_config('lock_timeout', %s, true)", (f"{config.index_lock_timeout_ms}ms",),
            )
            active_connection.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (collection_key,))
            state = active_connection.execute(
                "SELECT signature, active_collection, checked_at FROM manual_index_state WHERE collection_key = %s",
                (collection_key,),
            ).fetchone()
            documents = active_connection.execute(
                "SELECT manual_id, title, source_filename, document_hash FROM manual_documents ORDER BY manual_id",
            ).fetchall()
            signature = index_signature(config)
            now = datetime.now(timezone.utc)
            if state is None or state[0] != signature:
                collection = _rebuild_index(active_connection, client, documents, config)
                audited = True
            else:
                collection = state[1]
                exists = client.collection_exists(collection_name=collection)
                if not exists:
                    client.create_collection(
                        collection_name=collection,
                        vectors_config=models.VectorParams(
                            size=config.qdrant_vector_size, distance=models.Distance(config.qdrant_distance),
                        ),
                    )
                vectors = client.get_collection(collection_name=collection).config.params.vectors
                if (
                    not isinstance(vectors, models.VectorParams) or vectors.size != config.qdrant_vector_size
                    or vectors.distance != models.Distance(config.qdrant_distance)
                ):
                    raise SearchServiceError("게시된 검색 컬렉션의 벡터 계약이 색인 설정과 일치하지 않습니다.")
                audited = force or not exists or (now - state[2]).total_seconds() >= config.index_check_interval_seconds
                if audited:
                    _repair_index(active_connection, client, collection, documents, config)
            if audited:
                active_connection.execute(
                    """INSERT INTO manual_index_state (collection_key, signature, active_collection, checked_at)
                       VALUES (%s, %s, %s, %s)
                       ON CONFLICT (collection_key) DO UPDATE
                       SET signature = EXCLUDED.signature, active_collection = EXCLUDED.active_collection,
                           checked_at = EXCLUDED.checked_at""",
                    (collection_key, signature, collection, datetime.now(timezone.utc)),
                )
            manual_ids = [str(row[0]) for row in documents]
    except (
        psycopg.Error, OSError, ValidationError, ManualInputError, PipelineNotImplementedError,
        UnexpectedResponse, ResponseHandlingException, httpx.HTTPError,
    ) as error:
        # 원인 예외를 함께 남겨 저장소 점검 실패의 실제 지점을 로그에서 확인할 수 있게 한다.
        raise SearchServiceError(
            "검색 색인을 확인하거나 복구하지 못했습니다. 원본·DB·벡터 저장소와 모델 설정을 확인해 주세요."
        ) from error
    return collection, manual_ids


def active_collection(*, config: Settings = settings) -> str | None:
    """SQL에 게시된 현재 검색 세대 컬렉션 이름을 잠금 없이 확인한다."""
    if config.database_password is None:
        raise SearchServiceError("검색 색인 확인에 필요한 DATABASE_PASSWORD를 .env에 설정해 주세요.")
    try:
        with psycopg.connect(
            config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
        ) as connection:
            row = connection.execute(
                "SELECT active_collection FROM manual_index_state WHERE collection_key = %s",
                (index_key(config),),
            ).fetchone()
    except psycopg.Error:
        raise SearchServiceError("검색 색인 상태를 읽지 못했습니다. PostgreSQL 연결과 색인 상태 테이블을 확인해 주세요.") from None
    # 게시 전환은 원자적이므로 잠금 없이 읽어도 이전·새 세대 모두 유효한 이름이다.
    return row[0] if row else None
