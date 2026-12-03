"""FastAPI에 공통 API와 예외 응답을 제공하고 React UI 빌드 결과를 함께 서빙한다."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import settings
from app.schemas import HealthResponse
from app.services import (
    ConversationNotFoundError,
    ConversationServiceError,
    LLMConfigurationError,
    LLMInputError,
    LLMServiceError,
    ManualConflictError,
    ManualInputError,
    ManualStorageError,
    PipelineNotImplementedError,
    RAGInputTooLargeError,
    SearchServiceError,
)
from app.services.model_warmup import start_model_warmup

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """설정이 허용하면 시작 직후 백그라운드로 검색 모델을 미리 읽는다."""
    if settings.model_warmup_on_start:
        start_model_warmup()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url=settings.docs_path,
    description=(
        "장비 매뉴얼을 자동 검색·재정렬하고 근거에 따라 답변합니다. "
        "Markdown 업로드는 원문을 보관하고 JSONL 변환·DB 저장·벡터 색인을 수행합니다."
    ),
    lifespan=lifespan,
)
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def request_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """검증 오류에서 입력 원문을 제거해 API 키가 오류 응답으로 되돌아가지 않게 한다."""
    errors = [
        {
            "type": error["type"], "loc": error["loc"],
            "msg": "제공자 선택이 올바르지 않습니다." if error["type"] == "union_tag_invalid" else error["msg"],
        }
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.exception_handler(PipelineNotImplementedError)
async def pipeline_not_implemented(
    _request: Request, exc: PipelineNotImplementedError
) -> JSONResponse:
    """미구현 서비스 예외를 일관된 501 오류 응답으로 변환한다."""
    return JSONResponse(
        status_code=501,
        content={"detail": {"code": "not_implemented", "message": str(exc)}},
    )


@app.exception_handler(LLMConfigurationError)
@app.exception_handler(LLMInputError)
@app.exception_handler(LLMServiceError)
@app.exception_handler(SearchServiceError)
@app.exception_handler(RAGInputTooLargeError)
@app.exception_handler(ManualInputError)
@app.exception_handler(ManualConflictError)
@app.exception_handler(ManualStorageError)
@app.exception_handler(ConversationNotFoundError)
@app.exception_handler(ConversationServiceError)
async def service_error(
    _request: Request,
    exc: (
        LLMConfigurationError | LLMInputError | LLMServiceError | SearchServiceError | RAGInputTooLargeError
        | ManualInputError | ManualConflictError | ManualStorageError | ConversationNotFoundError
        | ConversationServiceError
    ),
) -> JSONResponse:
    """입력·매뉴얼·검색·AI·대화 저장 오류를 원문 노출 없이 HTTP 응답으로 전달한다."""
    logger.warning("service_error: %s: %s", type(exc).__name__, exc, exc_info=True)
    if isinstance(exc, LLMInputError):
        status, code = 422, "invalid_llm_selection"
    elif isinstance(exc, RAGInputTooLargeError):
        status, code = 422, "input_token_limit"
    elif isinstance(exc, LLMServiceError):
        status, code = 502, "llm_failed"
    elif isinstance(exc, LLMConfigurationError):
        status, code = 503, "llm_not_configured"
    elif isinstance(exc, ManualInputError):
        status, code = 422, "invalid_markdown"
    elif isinstance(exc, ManualConflictError):
        status, code = 409, "manual_already_exists"
    elif isinstance(exc, ManualStorageError):
        status, code = 503, "manual_storage_failed"
    elif isinstance(exc, ConversationNotFoundError):
        status, code = 404, "conversation_not_found"
    elif isinstance(exc, ConversationServiceError):
        status, code = 503, "conversation_unavailable"
    else:
        status, code = 503, "search_unavailable"
    return JSONResponse(
        status_code=status,
        content={"detail": {"code": code, "message": str(exc)}},
    )


@app.get(
    settings.health_path,
    tags=["system"],
    response_model=HealthResponse,
    summary="서버 생존 확인",
    description="FastAPI 서버의 응답만 확인합니다. DB/모델 연결 상태는 확인하지 않습니다.",
)
def health() -> HealthResponse:
    """DB·모델 상태와 별개로 FastAPI 서버가 응답하는지 확인한다."""
    return HealthResponse(app_name=settings.app_name, environment=settings.app_env)


# UI 빌드 결과가 없을 때는 run_server가 시작 전에 알리므로 여기서는 존재 확인을 미룬다.
# API·문서·상태 확인 경로를 가리지 않도록 UI는 마지막에 연결한다.
app.mount(
    settings.main_path,
    StaticFiles(directory=settings.ui_export_directory, html=True, check_dir=False),
    name="ui",
)
