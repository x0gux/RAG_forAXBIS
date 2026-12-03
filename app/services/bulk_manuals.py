"""변환한 Markdown의 JSONL을 먼저 검증하고 현재 문서만 일괄 등록한다."""

import hashlib
from contextlib import closing
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

import httpx
import psycopg
from psycopg.types.json import Jsonb
from pydantic import BaseModel, ConfigDict, Field
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

from app.core.config import Settings, settings
from app.schemas import ManualChunk, ManualCreateRequest
from app.services import ManualInputError, ManualStorageError, SearchServiceError
from app.services.indexing import ensure_index, index_key
from app.services.manual_metadata import extract_manual_metadata
from app.services.markdown import split_markdown
from app.services.search_models import search_models


class PreparedManual(BaseModel):
    """등록 전에 작성한 Markdown·JSONL의 경로와 변경 검증용 지문을 보관한다."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    manual_id: UUID
    title: str = Field(min_length=1)
    filename: str = Field(min_length=1)
    markdown_path: Path
    jsonl_path: Path
    document_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
    jsonl_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
    chunk_count: int = Field(ge=1)


def prepare_manual(
    markdown_path: Path, jsonl_path: Path, *, title: str | None = None,
    config: Settings = settings,
) -> PreparedManual:
    """원문과 메타데이터를 청크로 나누어 재실행 시 같은 식별자를 쓰는 JSONL을 작성한다."""
    original = markdown_path.read_bytes()
    document_hash = hashlib.sha256(original).hexdigest()
    manual_id = uuid5(NAMESPACE_URL, f"llmrag:manual:{document_hash}")
    payload = ManualCreateRequest(
        title=title or markdown_path.stem, filename=markdown_path.name, markdown=original,
    )
    metadata = extract_manual_metadata(payload)
    chunks = split_markdown(
        payload, manual_id, config=config, token_counter=search_models.count_embedding_tokens,
    )
    for chunk in chunks:
        chunk.metadata = metadata
        chunk.chunk_id = uuid5(manual_id, f"{chunk.chunk_index}:{chunk.content}")
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = "".join(chunk.model_dump_json() + "\n" for chunk in chunks).encode("utf-8")
    jsonl_path.write_bytes(serialized)
    return PreparedManual(
        manual_id=manual_id, title=payload.title, filename=payload.filename,
        markdown_path=markdown_path.resolve(), jsonl_path=jsonl_path.resolve(),
        document_hash=document_hash, jsonl_hash=hashlib.sha256(serialized).hexdigest(),
        chunk_count=len(chunks),
    )


def read_prepared_manual(manual: PreparedManual) -> tuple[bytes, bytes, list[ManualChunk]]:
    """준비 후 바뀐 파일을 거부하고 JSONL 식별자·순서·문서 정보를 검증한다."""
    original = manual.markdown_path.read_bytes()
    serialized = manual.jsonl_path.read_bytes()
    if hashlib.sha256(original).hexdigest() != manual.document_hash:
        raise ManualInputError(f"JSONL 준비 후 Markdown이 변경되었습니다: {manual.markdown_path}")
    if hashlib.sha256(serialized).hexdigest() != manual.jsonl_hash:
        raise ManualInputError(f"준비한 JSONL이 변경되었습니다: {manual.jsonl_path}")
    chunks = [ManualChunk.model_validate_json(line) for line in serialized.splitlines() if line.strip()]
    if len(chunks) != manual.chunk_count or len({chunk.chunk_id for chunk in chunks}) != len(chunks):
        raise ManualInputError(f"JSONL 청크 수 또는 식별자가 올바르지 않습니다: {manual.jsonl_path}")
    for index, chunk in enumerate(chunks):
        if (chunk.manual_id, chunk.chunk_index, chunk.title, chunk.source_filename) != (
            manual.manual_id, index, manual.title, manual.filename,
        ):
            raise ManualInputError(f"JSONL 문서 정보 또는 청크 순서가 올바르지 않습니다: {manual.jsonl_path}")
    return original, serialized, chunks


def import_prepared_manuals(
    prepared: list[PreparedManual], *, source_root: str, family_keys: dict[str, str],
    family_aliases: dict[str, str] | None = None,
    config: Settings = settings,
) -> dict[str, object]:
    """정규 문서를 먼저 커밋하고 누락 벡터를 복구하여 실패 후 같은 입력으로 이어 등록한다."""
    validated = [(manual, *read_prepared_manual(manual)) for manual in prepared]
    incoming_ids = [str(manual.manual_id) for manual in prepared]
    if set(incoming_ids) != set(family_keys) or len(incoming_ids) != len(set(incoming_ids)):
        raise ManualInputError("등록 문서의 식별자와 원본 계열 연결이 일치하지 않습니다.")
    if len(set(family_keys.values())) != len(family_keys) or any(not key.strip() for key in family_keys.values()):
        raise ManualInputError("원본 문서 계열은 비어 있지 않은 고유한 값이어야 합니다.")
    aliases = family_aliases or {}
    targets = {family: manual_id for manual_id, family in family_keys.items()}
    for alias, manual_id in aliases.items():
        if not alias.strip() or manual_id not in family_keys:
            raise ManualInputError("중복 문서 별칭은 준비한 문서의 식별자를 가리켜야 합니다.")
        if alias in targets and targets[alias] != manual_id:
            raise ManualInputError("하나의 문서 계열을 서로 다른 문서에 연결할 수 없습니다.")
    if config.database_password is None:
        raise ManualStorageError("매뉴얼 저장에 필요한 DATABASE_PASSWORD를 .env에 설정해 주세요.")

    root = str(Path(source_root).resolve())
    registered = 0
    skipped = 0
    resolved_ids: dict[str, str] = {}
    retired_ids: list[UUID] = []
    collection = ""
    committed = False
    indexed = False
    try:
        with closing(QdrantClient(
            url=str(config.qdrant_url),
            api_key=config.qdrant_api_key.get_secret_value() if config.qdrant_api_key else None,
            timeout=config.qdrant_timeout,
        )) as client:
            with psycopg.connect(
                config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
            ) as connection:
                collection, _ = ensure_index(client, config=config, connection=connection)
                existing = dict(connection.execute(
                    "SELECT document_hash, manual_id FROM manual_documents",
                ).fetchall())
                previous = dict(connection.execute(
                    "SELECT family_key, manual_id FROM manual_import_sources WHERE source_root = %s", (root,),
                ).fetchall())
                candidates = set()
                for manual, original, serialized, chunks in validated:
                    actual_id = existing.get(manual.document_hash)
                    if actual_id is None:
                        actual_id = manual.manual_id
                        directory = Path(config.manuals_directory) / str(actual_id)
                        directory.mkdir(parents=True, exist_ok=True)
                        canonical_source = directory / "source.md"
                        if canonical_source.exists() and canonical_source.read_bytes() != original:
                            raise ManualStorageError(f"보관 폴더의 원문이 등록 문서와 다릅니다: {actual_id}")
                        canonical_source.write_bytes(original)
                        (directory / "chunks.jsonl").write_bytes(serialized)
                        connection.execute(
                            """INSERT INTO manual_documents
                               (manual_id, title, source_filename, index_jsonl_path, document_hash, import_managed)
                               VALUES (%s, %s, %s, %s, %s, TRUE)""",
                            (actual_id, manual.title, manual.filename, f"{actual_id}/chunks.jsonl", manual.document_hash),
                        )
                        with connection.cursor() as cursor:
                            cursor.executemany(
                                """INSERT INTO manual_chunks (chunk_id, manual_id, chunk_index, payload)
                                   VALUES (%s, %s, %s, %s)""",
                                [
                                    (chunk.chunk_id, actual_id, chunk.chunk_index, Jsonb(chunk.model_dump(mode="json")))
                                    for chunk in chunks
                                ],
                            )
                        existing[manual.document_hash] = actual_id
                        registered += 1
                    else:
                        skipped += 1
                    key = family_keys[str(manual.manual_id)]
                    old_id = previous.get(key)
                    if old_id is not None and old_id != actual_id:
                        candidates.add(old_id)
                    resolved_ids[str(manual.manual_id)] = str(actual_id)
                    connection.execute(
                        """INSERT INTO manual_import_sources (source_root, family_key, manual_id)
                           VALUES (%s, %s, %s)
                           ON CONFLICT (source_root, family_key) DO UPDATE SET manual_id = EXCLUDED.manual_id""",
                        (root, key, actual_id),
                    )
                for alias, prepared_id in aliases.items():
                    actual_id = UUID(resolved_ids[prepared_id])
                    old_id = previous.get(alias)
                    if old_id is not None and old_id != actual_id:
                        candidates.add(old_id)
                    connection.execute(
                        """INSERT INTO manual_import_sources (source_root, family_key, manual_id)
                           VALUES (%s, %s, %s)
                           ON CONFLICT (source_root, family_key) DO UPDATE SET manual_id = EXCLUDED.manual_id""",
                        (root, alias, actual_id),
                    )
                if candidates:
                    retired_ids = [row[0] for row in connection.execute(
                        """SELECT manual_id FROM manual_documents AS documents
                           WHERE manual_id = ANY(%s) AND import_managed
                             AND NOT EXISTS (SELECT 1 FROM manual_import_sources AS sources
                                             WHERE sources.manual_id = documents.manual_id)""",
                        (list(candidates),),
                    ).fetchall()]
                    if retired_ids:
                        connection.execute("DELETE FROM manual_documents WHERE manual_id = ANY(%s)", (retired_ids,))
                # 대량 임베딩 실패에도 정규 청크와 컬렉션 포인터를 보존해 누락 벡터만 이어 처리한다.
                connection.execute(
                    """UPDATE manual_index_state
                       SET checked_at = CURRENT_TIMESTAMP - make_interval(secs => %s)
                       WHERE collection_key = %s""",
                    (config.index_check_interval_seconds + 1, index_key(config)),
                )
                chunk_count = connection.execute("SELECT count(*) FROM manual_chunks").fetchone()[0]
            committed = True
            with psycopg.connect(
                config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
            ) as connection:
                collection, active_ids = ensure_index(client, config=config, connection=connection, force=True)
                # 같은 잠금 안에서 DB에 없는 문서를 제거하므로 이전 정리 실패도 재실행으로 복구한다.
                deleted = client.delete(
                    collection_name=collection,
                    points_selector=models.FilterSelector(filter=models.Filter(must_not=[
                        models.FieldCondition(key="manual_id", match=models.MatchAny(any=active_ids)),
                    ])),
                    wait=True,
                )
                if deleted.status != models.UpdateStatus.COMPLETED:
                    raise SearchServiceError("교체 문서의 검색 벡터 정리를 확인하지 못했습니다.")
            indexed = True
            for manual_id in retired_ids:
                directory = (Path(config.manuals_directory) / str(manual_id)).resolve()
                directory.relative_to(Path(config.manuals_directory).resolve())
                for path in directory.iterdir():
                    if path.name == "source.md" or (path.name.startswith("chunks") and path.suffix == ".jsonl"):
                        path.unlink()
                directory.rmdir()
    except (psycopg.Error, OSError, SearchServiceError, UnexpectedResponse, ResponseHandlingException, httpx.HTTPError):
        if committed and not indexed:
            detail = (
                "원본·JSONL·DB 등록은 완료됐으나 검색 색인 또는 교체 벡터 정리를 완료하지 못했습니다. "
                "같은 입력으로 다시 실행하면 보관한 정규 청크의 누락 벡터부터 이어 처리합니다."
            )
        elif committed:
            detail = "DB 등록과 검색 색인은 완료됐으나 교체 문서 파일 정리에 실패했습니다."
        else:
            detail = "일괄 문서 등록이 완료되지 않았습니다."
        raise ManualStorageError(f"{detail} 원본·JSONL·PostgreSQL·Qdrant를 확인해 주세요.") from None
    return {
        "registered": registered, "skipped": skipped, "replaced": len(retired_ids),
        "chunk_count": chunk_count, "collection": collection, "manual_ids": resolved_ids,
    }
