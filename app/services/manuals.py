"""Markdown 원본과 JSONL을 보관하고 PostgreSQL·Qdrant에 검색 문서를 등록·조회한다."""

import hashlib
from pathlib import Path
from uuid import uuid4

import httpx
import psycopg
from psycopg.types.json import Jsonb
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

from app.core.config import Settings, settings
from app.schemas import (
    ManualCreateRequest,
    ManualCreateResponse,
    ManualSource,
    ManualSummary,
)
from app.services import ManualConflictError, ManualInputError, ManualStorageError
from app.services.indexing import ensure_index, index_key
from app.services.manual_metadata import extract_manual_metadata
from app.services.markdown import split_markdown
from app.services.search_models import search_models


def list_registered_manuals(*, config: Settings = settings) -> list[ManualSummary]:
    """등록되어 검색 대상에 포함된 매뉴얼을 최근 등록 순으로 조회한다."""
    if config.database_password is None:
        raise ManualStorageError("매뉴얼 저장에 필요한 DATABASE_PASSWORD를 .env에 설정해 주세요.")
    try:
        with psycopg.connect(
            config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
        ) as connection:
            rows = connection.execute(
                """SELECT manual_id, title, source_filename, created_at
                   FROM manual_documents ORDER BY created_at DESC""",
            ).fetchall()
    except psycopg.Error:
        raise ManualStorageError(
            "매뉴얼 목록을 읽지 못했습니다. PostgreSQL 연결과 테이블을 확인해 주세요."
        ) from None
    return [ManualSummary(
        manual_id=manual_id, title=title, source_filename=filename, created_at=created_at,
    ) for manual_id, title, filename, created_at in rows]


def list_markdown_sources(*, config: Settings = settings) -> list[ManualSource]:
    """변환된 Markdown 폴더의 파일을 이름 순으로 조회하고 등록 여부를 표시한다."""
    directory = Path(config.document_markdown_directory)
    if not directory.is_dir():
        return []
    files = sorted(path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == ".md")
    # 내용 해시로 등록 여부를 판단하므로 파일명이 달라도 같은 원문은 등록된 것으로 표시된다.
    hashes = [hashlib.sha256(path.read_bytes()).hexdigest() for path in files]
    registered = {}
    if hashes and config.database_password is not None:
        try:
            with psycopg.connect(
                config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
            ) as connection:
                rows = connection.execute(
                    "SELECT document_hash FROM manual_documents WHERE document_hash = ANY(%s)",
                    (hashes,),
                ).fetchall()
        except psycopg.Error:
            raise ManualStorageError(
                "데이터 폴더 파일의 등록 여부를 읽지 못했습니다. PostgreSQL 연결을 확인해 주세요."
            ) from None
        registered = {row[0] for row in rows}
    return [ManualSource(
        filename=path.name, size_bytes=path.stat().st_size, registered=document_hash in registered,
    ) for path, document_hash in zip(files, hashes, strict=True)]


def import_markdown_source(filename: str, *, config: Settings = settings) -> ManualCreateResponse:
    """데이터 폴더의 Markdown 파일을 다시 업로드하지 않고 등록 절차로 처리한다."""
    path = Path(config.document_markdown_directory) / filename
    if not path.is_file():
        raise ManualInputError("데이터 폴더에서 해당 파일을 찾을 수 없습니다. 목록을 새로고침해 주세요.")
    try:
        payload = ManualCreateRequest(
            title=Path(filename).stem, filename=filename, markdown=path.read_bytes(),
        )
    except ValueError as exc:
        raise ManualInputError(str(exc.errors()[0]["msg"])) from None
    return register_manual(payload, config=config)


def register_manual(
    payload: ManualCreateRequest, *, config: Settings = settings,
) -> ManualCreateResponse:
    """공유 잠금 안에서 문서를 등록하고 실패 시 정리하되 불확실한 커밋의 원본·벡터는 보존한다."""
    manual_id = uuid4()
    metadata = extract_manual_metadata(payload)
    chunks = split_markdown(
        payload, manual_id, config=config, token_counter=search_models.count_embedding_tokens,
    )
    for chunk in chunks:
        chunk.metadata = metadata
    # 파일명이 바뀌어도 같은 원문을 중복 등록하지 않도록 내용만 식별한다.
    document_hash = hashlib.sha256(payload.markdown.encode("utf-8")).hexdigest()
    directory = Path(config.manuals_directory) / str(manual_id)
    source_file = directory / "source.md"
    jsonl_file = directory / "chunks.jsonl"
    directory_created = False
    vectors_started = False
    commit_started = False
    committed = False
    client = None
    active_collection = config.qdrant_collection

    if config.database_password is None:
        raise ManualStorageError("매뉴얼 저장에 필요한 DATABASE_PASSWORD를 .env에 설정해 주세요.")

    try:
        client = QdrantClient(
            url=str(config.qdrant_url),
            api_key=config.qdrant_api_key.get_secret_value() if config.qdrant_api_key else None,
            timeout=config.qdrant_timeout,
        )
        with psycopg.connect(
            config.database_url.get_secret_value(),
            connect_timeout=config.database_connect_timeout,
        ) as connection:
            active_collection, _ = ensure_index(client, config=config, connection=connection)
            inserted = connection.execute(
                """INSERT INTO manual_documents
                    (manual_id, title, source_filename, index_jsonl_path, document_hash)
                   VALUES (%s, %s, %s, %s, %s)
                   ON CONFLICT (document_hash) DO NOTHING RETURNING manual_id""",
                (
                    manual_id, payload.title, payload.filename, f"{manual_id}/chunks.jsonl", document_hash,
                ),
            ).fetchone()
            if inserted is None:
                raise ManualConflictError("같은 Markdown 원문이 이미 등록되어 있습니다.")

            vectors = client.get_collection(active_collection).config.params.vectors
            if (
                not isinstance(vectors, models.VectorParams)
                or vectors.size != config.qdrant_vector_size
                or vectors.distance != models.Distance(config.qdrant_distance)
            ):
                raise ManualStorageError("Qdrant 컬렉션의 벡터 크기·거리 설정이 JSON 설정과 다릅니다.")

            with connection.cursor() as cursor:
                cursor.executemany(
                    """INSERT INTO manual_chunks (chunk_id, manual_id, chunk_index, payload)
                       VALUES (%s, %s, %s, %s)""",
                    [
                        (
                            chunk.chunk_id, manual_id, chunk.chunk_index,
                            Jsonb(chunk.model_dump(mode="json")),
                        )
                        for chunk in chunks
                    ],
                )

            directory.mkdir(parents=True, exist_ok=False)
            directory_created = True
            source_file.write_text(payload.markdown, encoding="utf-8", newline="")
            with jsonl_file.open("w", encoding="utf-8", newline="\n") as stream:
                for chunk in chunks:
                    stream.write(chunk.model_dump_json() + "\n")

            for start in range(0, len(chunks), config.manual_index_batch_size):
                points = [
                    models.PointStruct(
                        id=str(chunk.chunk_id),
                        vector=search_models.embed(chunk.content, truncate=False),
                        payload=chunk.model_dump(mode="json"),
                    )
                    for chunk in chunks[start:start + config.manual_index_batch_size]
                ]
                # 응답이 끊겨도 서버에 일부 포인트가 남을 수 있어 요청 전부터 정리 대상으로 기록한다.
                vectors_started = True
                indexed = client.upsert(collection_name=active_collection, points=points, wait=True)
                if indexed.status != models.UpdateStatus.COMPLETED:
                    raise ManualStorageError("Qdrant 색인 완료를 확인하지 못했습니다. 이번 등록은 취소합니다.")
            commit_started = True
        committed = True
    except (psycopg.Error, OSError, UnexpectedResponse, ResponseHandlingException, httpx.HTTPError):
        raise ManualStorageError(
            "매뉴얼 등록에 실패했습니다. PostgreSQL 테이블·연결, Qdrant와 저장 폴더를 확인해 주세요. "
            f"등록 ID: {manual_id}"
        ) from None
    finally:
        cleanup_failed = False
        canonical_cleanup_confirmed = True
        if not committed:
            if commit_started:
                # 커밋 응답이 끊겼을 때 실제 DB에는 반영되었을 수 있어 UUID로 이번 행만 정리한다.
                try:
                    with psycopg.connect(
                        config.database_url.get_secret_value(),
                        connect_timeout=config.database_connect_timeout,
                    ) as cleanup_connection:
                        # 커밋 여부가 불확실한 행의 보상 삭제도 색인 재구성과 같은 잠금을 사용한다.
                        cleanup_connection.execute(
                            "SELECT set_config('lock_timeout', %s, true)", (f"{config.index_lock_timeout_ms}ms",),
                        )
                        cleanup_connection.execute(
                            "SELECT pg_advisory_xact_lock(hashtext(%s))", (index_key(config),),
                        )
                        cleanup_connection.execute(
                            "DELETE FROM manual_documents WHERE manual_id = %s", (manual_id,),
                        )
                except psycopg.Error:
                    cleanup_failed = True
                    # 커밋·보상 결과가 모두 불명확하면 실제로 저장됐을 수 있는 원본과 벡터를 보존한다.
                    canonical_cleanup_confirmed = False
            if vectors_started and canonical_cleanup_confirmed:
                try:
                    client.delete(
                        collection_name=active_collection,
                        points_selector=models.PointIdsList(points=[str(chunk.chunk_id) for chunk in chunks]),
                        wait=True,
                    )
                except (UnexpectedResponse, ResponseHandlingException, httpx.HTTPError):
                    cleanup_failed = True
            if directory_created and canonical_cleanup_confirmed:
                try:
                    source_file.unlink(missing_ok=True)
                    jsonl_file.unlink(missing_ok=True)
                    directory.rmdir()
                except OSError:
                    cleanup_failed = True
        if client is not None:
            client.close()
        if cleanup_failed:
            raise ManualStorageError(
                f"매뉴얼 등록에 실패했고 일부 데이터를 정리하지 못했습니다. 등록 ID {manual_id}를 확인해 주세요."
            ) from None

    return ManualCreateResponse(
        manual_id=manual_id,
        page_count=len({chunk.page_number for chunk in chunks if chunk.page_number is not None}),
        chunk_count=len(chunks),
        source_path=f"{manual_id}/source.md",
        jsonl_path=f"{manual_id}/chunks.jsonl",
        metadata=metadata,
    )
