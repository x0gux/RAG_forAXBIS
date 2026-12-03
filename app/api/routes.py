"""검증된 요청을 매뉴얼 처리와 검색·답변 서비스로 전달한다."""

from pathlib import PurePosixPath
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Cookie, File, HTTPException, Request, Response, UploadFile
from pydantic import ValidationError

from app.core.config import settings
from app.schemas import (
    QuestionRequest,
    QuestionResponse,
    ErrorResponse,
    ManualCreateRequest,
    ManualCreateResponse,
    ManualImportRequest,
    ManualListResponse,
    ManualSourceListResponse,
    LLMProviderCredentials,
    LLMProvidersResponse,
    LLMModelsResponse,
    ConversationCreateResponse,
    ConversationDetailResponse,
    ConversationListResponse,
    EquipmentCatalogResponse,
)
from app.services import conversations, equipment, llm, manuals
from app.services.document_conversion import pdf_markdown
from app.services import ManualInputError

router = APIRouter(prefix=settings.api_prefix)


@router.get("/llm/providers", tags=["llm"], response_model=LLMProvidersResponse)
def get_llm_providers() -> LLMProvidersResponse:
    """키를 노출하지 않고 제공자 목록과 등록된 키에 따른 초기 선택을 반환한다."""
    return llm.get_providers()


@router.post("/llm/models", tags=["llm"], response_model=LLMModelsResponse)
def get_llm_models(credentials: LLMProviderCredentials) -> LLMModelsResponse:
    """입력하거나 등록한 키로 제공자의 모델과 전용 옵션을 조회하며 키는 저장하지 않는다."""
    return llm.list_models(credentials)


@router.post(
    "/manuals",
    tags=["manuals"],
    response_model=ManualCreateResponse,
    status_code=201,
    responses={
        409: {"model": ErrorResponse, "description": "같은 Markdown 원문이 이미 등록되어 있습니다."},
        413: {"model": ErrorResponse, "description": "파일이 JSON의 업로드 한도를 초과했습니다."},
        422: {"description": "파일명이나 Markdown·PDF 원문이 올바르지 않습니다."},
        503: {"model": ErrorResponse, "description": "파일·DB·벡터 색인을 저장하지 못했습니다."},
    },
    summary="Markdown·PDF 업로드와 자동 JSONL·RAG 등록",
    description=(
        "multipart/form-data의 file 필드로 UTF-8 .md 또는 텍스트 .pdf 파일 하나를 받습니다. "
        "원문·JSONL·PostgreSQL·Qdrant 등록을 완료한 뒤 201을 반환합니다. "
        "확장자를 제외한 파일명을 문서명으로 사용하며 추가 문서 정보를 받지 않습니다. "
        "제조사·로봇 모델·매뉴얼 버전은 파일명과 문서의 명시 표기에서 자동 추출하고 "
        "확인할 수 없는 항목은 metadata의 빈 목록으로 반환합니다."
    ),
)
def create_manual(
    file: Annotated[UploadFile, File(description="UTF-8로 저장한 .md 파일 또는 텍스트가 있는 .pdf 파일")],
) -> ManualCreateResponse:
    """파일 크기·형식을 검사하고 파일명에서 제목 등을 만들어 자동 메타데이터·청킹 서비스로 전달한다."""
    raw = file.file.read(settings.manual_max_upload_bytes + 1)
    if len(raw) > settings.manual_max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail={"code": "upload_too_large", "message": "매뉴얼 파일이 등록 업로드 크기 한도를 초과했습니다."},
        )
    filename = file.filename or ""
    posix_name = PurePosixPath(filename.replace("\\", "/"))
    try:
        if posix_name.suffix.lower() == ".pdf":
            # PDF에서 페이지 출처·표를 추출한 Markdown으로 같은 등록 절차를 진행한다.
            markdown, _, _ = pdf_markdown(raw)
        else:
            markdown = raw
        payload = ManualCreateRequest(
            title=posix_name.stem,
            filename=filename,
            markdown=markdown,
        )
    except ValidationError as exc:
        errors = exc.errors(include_input=False, include_context=False)
        message = " / ".join(f"{error['loc'][0]}: {error['msg']}" for error in errors)
        raise ManualInputError(message) from None
    except ValueError as error:
        # PDF가 암호·이미지 문서여서 변환에 실패하면 등록 대신 422로 안내한다.
        raise ManualInputError(str(error)) from None
    return manuals.register_manual(payload)


@router.get(
    "/manuals/documents",
    tags=["manuals"],
    response_model=ManualListResponse,
    responses={503: {"model": ErrorResponse, "description": "매뉴얼 목록을 읽지 못했습니다."}},
    summary="등록된 매뉴얼 목록",
    description="검색 대상에 포함된 매뉴얼을 최근 등록 순으로 반환합니다.",
)
def get_manual_documents() -> ManualListResponse:
    """등록된 매뉴얼의 제목·원본 파일명 목록을 조회 서비스에 전달한다."""
    return ManualListResponse(manuals=manuals.list_registered_manuals())


@router.get(
    "/manuals/sources",
    tags=["manuals"],
    response_model=ManualSourceListResponse,
    responses={503: {"model": ErrorResponse, "description": "데이터 폴더 파일의 등록 여부를 읽지 못했습니다."}},
    summary="데이터 폴더 Markdown 목록",
    description=(
        "JSON의 `document_markdown_directory` 폴더의 .md 파일을 이름 순으로 반환하고, "
        "내용 해시로 이미 등록된 파일을 표시합니다."
    ),
)
def get_manual_sources() -> ManualSourceListResponse:
    """데이터 폴더의 Markdown 파일과 등록 여부를 조회 서비스에 전달한다."""
    return ManualSourceListResponse(sources=manuals.list_markdown_sources())


@router.post(
    "/manuals/import",
    tags=["manuals"],
    response_model=ManualCreateResponse,
    status_code=201,
    responses={
        409: {"model": ErrorResponse, "description": "같은 Markdown 원문이 이미 등록되어 있습니다."},
        422: {"description": "파일 이름이 올바르지 않거나 폴더에서 파일을 찾을 수 없습니다."},
        503: {"model": ErrorResponse, "description": "파일·DB·벡터 색인을 저장하지 못했습니다."},
    },
    summary="데이터 폴더 Markdown 등록",
    description=(
        "`document_markdown_directory` 폴더의 파일 이름을 받아 같은 내용의 업로드와 "
        "동일한 절차로 등록합니다. 이미 등록된 원문은 `409`로 거부되어 다시 색인되지 않습니다."
    ),
)
def import_manual(payload: ManualImportRequest) -> ManualCreateResponse:
    """검증한 파일 이름으로 데이터 폴더의 Markdown을 등록 서비스에 전달한다."""
    return manuals.import_markdown_source(payload.filename)


@router.post(
    "/questions",
    tags=["questions"],
    response_model=QuestionResponse,
    responses={
        422: {"description": "입력 형식이 잘못되었거나 필수 입력이 토큰 한도를 초과했습니다."},
        501: {"model": ErrorResponse, "description": "AI 제공자나 필요한 추론 의존성이 구현·설치되지 않았습니다."},
        502: {"model": ErrorResponse, "description": "AI 호출 또는 근거 판단 응답이 실패했습니다."},
        503: {"model": ErrorResponse, "description": "검색·대화 저장소나 AI 설정을 사용할 수 없습니다."},
    },
    summary="매뉴얼 자동 검색과 근거 기반 답변",
    description=(
        "질문으로 전체 매뉴얼의 후보를 검색·재정렬하고 토큰 한도 안에서 AI에 전달합니다. "
        "서버 세션 쿠키로 이전 문맥을 유지하며 후속 질문의 생략된 대상을 보완합니다. "
        "근거가 부족하면 JSON 한도 안에서 추가 검색합니다. "
        "컬렉션이 없거나 비어 있으면 LLM의 일반 답변을 생성하며 검색 장애는 오류로 알립니다."
    ),
)
def create_question(
    payload: QuestionRequest, request: Request, response: Response,
    session_id: Annotated[UUID | None, Cookie(alias="llmrag_session")] = None,
) -> QuestionResponse:
    """질문별 AI 선택을 검증하고 대화 문맥으로 답한 성공 세션만 쿠키로 이어 준다."""
    selection = llm.resolve_selection(payload.llm)
    payload = payload.model_copy(update={"llm": selection})
    # 본문에 세션 식별자가 있으면 UI가 선택한 대화를 이어가고, 없으면 쿠키 세션을 따른다.
    requested_session = payload.session_id if payload.session_id is not None else session_id
    result, resolved_session_id = conversations.answer_in_conversation(payload, requested_session)
    response.set_cookie(
        key="llmrag_session", value=str(resolved_session_id),
        max_age=settings.conversation_ttl_seconds, path=f"{settings.api_prefix}/questions",
        secure=request.url.scheme == "https", httponly=True, samesite="lax",
    )
    return result


@router.post(
    "/conversations",
    tags=["conversations"],
    response_model=ConversationCreateResponse,
    status_code=201,
    responses={503: {"model": ErrorResponse, "description": "대화 저장소를 사용할 수 없습니다."}},
    summary="빈 대화 세션 생성",
    description=(
        "쿠키 세션과 무관한 새 대화를 시작할 식별자를 발급합니다. "
        "빈 세션은 답변이 저장될 때까지 목록에 나타나지 않습니다."
    ),
)
def create_conversation() -> ConversationCreateResponse:
    """빈 세션 생성을 저장 서비스에 전달하고 발급한 식별자를 반환한다."""
    return ConversationCreateResponse(session_id=conversations.create_conversation())


@router.get(
    "/conversations",
    tags=["conversations"],
    response_model=ConversationListResponse,
    responses={503: {"model": ErrorResponse, "description": "대화 저장소를 사용할 수 없습니다."}},
    summary="보관 중인 대화 세션 목록",
    description="보관 기간이 남은 세션을 최근 갱신 순으로 요약해 반환합니다. 제목은 각 세션의 첫 질문입니다.",
)
def get_conversations() -> ConversationListResponse:
    """대화 세션의 요약 목록을 최근 갱신 순으로 조회 서비스에 전달한다."""
    return ConversationListResponse(conversations=conversations.list_conversations())


@router.get(
    "/conversations/{session_id}",
    tags=["conversations"],
    response_model=ConversationDetailResponse,
    responses={
        404: {"model": ErrorResponse, "description": "세션이 없거나 보관 기간이 지났습니다."},
        503: {"model": ErrorResponse, "description": "대화 저장소를 사용할 수 없습니다."},
    },
    summary="대화 세션 이력 조회",
)
def get_conversation(session_id: UUID) -> ConversationDetailResponse:
    """한 세션의 원질문·독립 질문·답변 이력을 저장 순서대로 반환한다."""
    return conversations.read_conversation(session_id)


@router.delete(
    "/conversations/{session_id}",
    tags=["conversations"],
    status_code=204,
    responses={
        404: {"model": ErrorResponse, "description": "세션이 없거나 보관 기간이 지났습니다."},
        503: {"model": ErrorResponse, "description": "대화 저장소를 사용할 수 없습니다."},
    },
    summary="대화 세션 삭제",
)
def delete_conversation(session_id: UUID) -> Response:
    """세션 이력을 삭제하고 남은 내용이 없음을 204 응답으로 알린다."""
    conversations.delete_conversation(session_id)
    return Response(status_code=204)


@router.get(
    "/equipment",
    tags=["equipment"],
    response_model=EquipmentCatalogResponse,
    responses={503: {"model": ErrorResponse, "description": "색인 상태나 벡터 저장소를 사용할 수 없습니다."}},
    summary="등록 장비 카탈로그 조회",
    description=(
        "게시된 검색 색인의 메타데이터에서 확인한 제조사·로봇 모델 목록을 반환합니다. "
        "아직 색인을 만들지 않았으면 빈 목록을 반환합니다."
    ),
)
def get_equipment() -> EquipmentCatalogResponse:
    """등록 문서에서 확인한 제조사·로봇 모델 카탈로그를 조회 서비스에 전달한다."""
    return equipment.list_equipment()
