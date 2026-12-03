"""서버 시작 후 등록 문서가 있으면 검색 모델을 백그라운드로 미리 읽는다."""

import logging
import threading
import time
from uuid import uuid4

import psycopg

from app.core.config import Settings, settings
from app.schemas import Source
from app.services.search_models import search_models

logger = logging.getLogger(__name__)

WARMUP_RETRY_SECONDS = 15.0
WARMUP_MAX_ATTEMPTS = 40


def registered_document_count(config: Settings) -> int | None:
    """등록 문서 수를 확인하고 저장소를 못 읽으면 None을 반환한다."""
    try:
        with psycopg.connect(
            config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
        ) as connection:
            return connection.execute("SELECT count(*) FROM manual_documents").fetchone()[0]
    except (psycopg.Error, ValueError):
        return None


def warm_models_once(config: Settings) -> None:
    """임베딩·재정렬 모델을 한 번씩 호출해 가중치를 메모리에 올린다."""
    sample = Source(
        manual_id=uuid4(), chunk_id=uuid4(), title="워밍업",
        content="모델을 미리 읽기 위한 확인 문장입니다.",
    )
    search_models.embed("모델 워밍업")
    search_models.rerank("모델 워밍업", [sample])


def warm_models_with_retry(*, config: Settings = settings) -> None:
    """모델 로딩을 일정 간격으로 재시도해 메모리가 확보되면 미리 읽어 둔다."""
    count = registered_document_count(config)
    if count is None:
        print("모델 워밍업 건너뜀: 저장소 상태를 확인하지 못했습니다.", flush=True)
        return
    if count == 0:
        print("모델 워밍업 건너뜀: 등록 문서가 없습니다.", flush=True)
        return
    print("모델 워밍업 시작: 임베딩·재정렬 모델을 미리 읽습니다.", flush=True)
    for attempt in range(1, WARMUP_MAX_ATTEMPTS + 1):
        try:
            warm_models_once(config)
        except Exception as error:
            # 백그라운드 재시도 루프에서는 실패 종류와 무관하게 기록 후 다음 시도로 넘어간다.
            print(f"모델 워밍업 {attempt}/{WARMUP_MAX_ATTEMPTS}회 실패: {error}", flush=True)
            time.sleep(WARMUP_RETRY_SECONDS)
            continue
        print("모델 워밍업 완료: 첫 질문부터 빠르게 답변됩니다.", flush=True)
        return
    print("모델 워밍업을 포기했습니다. 첫 질문에서 모델을 읽습니다.", flush=True)


def start_model_warmup(*, config: Settings = settings) -> None:
    """모델 워밍업을 서버 응답을 막지 않는 데몬 스레드로 시작한다."""
    threading.Thread(target=warm_models_with_retry, kwargs={"config": config}, daemon=True).start()
