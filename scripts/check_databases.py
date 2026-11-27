"""PostgreSQL 연결과 Qdrant 컬렉션의 준비 상태를 확인한다."""

import argparse
from contextlib import closing

import httpx
import psycopg
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

from app.core.config import settings
from app.services.indexing import index_key, index_signature


def main() -> None:
    """DB와 게시된 물리 색인을 점검하고 Qdrant 단독 준비 시에만 논리 컬렉션을 생성한다."""
    parser = argparse.ArgumentParser(description="PostgreSQL·Qdrant 연결 확인")
    parser.add_argument(
        "--qdrant-only", action="store_true", help="PostgreSQL을 제외하고 Qdrant만 확인"
    )
    parser.add_argument(
        "--initialize-qdrant",
        action="store_true",
        help="설정한 Qdrant 컬렉션이 없을 때 생성",
    )
    args = parser.parse_args()
    collection = settings.qdrant_collection

    if not args.qdrant_only:
        if not settings.database_password:
            raise SystemExit(".env의 DATABASE_PASSWORD에 PostgreSQL 비밀번호를 설정해 주세요.")
        try:
            with psycopg.connect(
                settings.database_url.get_secret_value(),
                connect_timeout=settings.database_connect_timeout,
            ) as connection:
                connection.execute("SELECT 1")
                if connection.execute("SELECT to_regclass('manual_index_state')").fetchone()[0] is not None:
                    state = connection.execute(
                        "SELECT signature, active_collection FROM manual_index_state WHERE collection_key = %s",
                        (index_key(settings),),
                    ).fetchone()
                    if state is not None:
                        if state[0] != index_signature(settings):
                            raise SystemExit("활성 색인이 이전 설정으로 만들어졌습니다. 다음 질문·업로드에서 새 설정으로 자동 재구성합니다.")
                        collection = state[1]
        except psycopg.Error:
            raise SystemExit(
                "PostgreSQL 연결에 실패했습니다. JSON 접속 설정과 .env의 비밀번호를 확인해 주세요."
            ) from None
        print("PostgreSQL: 연결 확인 완료")

    expected_distance = models.Distance(settings.qdrant_distance)
    try:
        with closing(
            QdrantClient(
                url=str(settings.qdrant_url),
                api_key=(
                    settings.qdrant_api_key.get_secret_value()
                    if settings.qdrant_api_key
                    else None
                ),
                timeout=settings.qdrant_timeout,
            )
        ) as client:
            if not client.collection_exists(collection):
                if args.initialize_qdrant:
                    client.create_collection(
                        collection_name=collection,
                        vectors_config=models.VectorParams(
                            size=settings.qdrant_vector_size, distance=expected_distance
                        ),
                    )
                    print("Qdrant: 컬렉션 생성 완료")
                else:
                    raise SystemExit(
                        "Qdrant 컬렉션이 없습니다. --initialize-qdrant 옵션으로 생성해 주세요."
                    )

            vectors = client.get_collection(collection).config.params.vectors
            if (
                not isinstance(vectors, models.VectorParams)
                or vectors.size != settings.qdrant_vector_size
                or vectors.distance != expected_distance
            ):
                raise SystemExit(
                    f"Qdrant 컬렉션이 JSON의 {settings.qdrant_vector_size}차원·"
                    f"{expected_distance.value} 설정과 다릅니다. 기존 컬렉션은 변경하지 않았습니다."
                )
    except (UnexpectedResponse, ResponseHandlingException, httpx.HTTPError, httpx.InvalidURL):
        raise SystemExit(
            "Qdrant 연결에 실패했습니다. JSON 접속 설정과 .env의 인증 설정을 확인해 주세요."
        ) from None
    print(
        "Qdrant: 연결 및 컬렉션 설정 확인 완료 "
        f"({settings.qdrant_vector_size}차원, {expected_distance.value})"
    )


if __name__ == "__main__":
    main()
