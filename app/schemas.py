from datetime import datetime
from pathlib import PurePosixPath
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
    ValidationInfo,
    field_validator,
    model_validator,
)


class ApiModel(BaseModel):
    """공통 문자열 정리와 허용 필드 검증을 적용한다."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid", hide_input_in_errors=True)


def check_markdown_filename(value: str) -> str:
    """업로드 경로를 제거하고 Markdown 확장자인 파일명을 확인한다."""
    name = PurePosixPath(value.replace("\\", "/")).name
    if "\x00" in name or PurePosixPath(name).suffix.lower() != ".md":
        raise ValueError("확장자가 .md인 Markdown 파일만 업로드해 주세요.")
    return name


def check_manual_filename(value: str) -> str:
    """업로드 경로를 제거하고 매뉴얼 지원 확장자(.md·.pdf)인 파일명을 확인한다."""
    name = PurePosixPath(value.replace("\\", "/")).name
    if "\x00" in name or PurePosixPath(name).suffix.lower() not in {".md", ".pdf"}:
        raise ValueError("확장자가 .md 또는 .pdf인 매뉴얼 파일만 업로드할 수 있습니다.")
    return name


class HealthResponse(ApiModel):
    """서버 생존 상태와 실행 환경을 담는다."""

    status: Literal["ok"] = "ok"
    app_name: str
    environment: str
    mode: Literal["scaffold"] = "scaffold"


class ManualCreateRequest(ApiModel):
    """업로드한 Markdown 파일과 파일명에서 만든 문서명을 검증한다."""

    title: str = Field(min_length=1, description="문서명")
    filename: str = Field(min_length=1)
    markdown: Annotated[str, StringConstraints(strip_whitespace=False, min_length=1)]

    @field_validator("filename")
    @classmethod
    def validate_markdown_filename(cls, value: str) -> str:
        """업로드한 경로를 제거하고 매뉴얼 지원 확장자인 파일명을 확인한다."""
        return check_manual_filename(value)

    @field_validator("markdown", mode="before")
    @classmethod
    def decode_markdown(cls, value: str | bytes) -> str:
        """UTF-8 원문을 들여쓰기와 줄바꿈을 유지하여 읽고 빈 본문을 거부한다."""
        try:
            text = value.decode("utf-8-sig") if isinstance(value, bytes) else value
        except UnicodeDecodeError:
            raise ValueError("Markdown 파일을 UTF-8로 저장해 주세요.") from None
        if isinstance(text, str) and not text.strip():
            raise ValueError("Markdown 본문이 비어 있습니다.")
        return text


class ManualMetadata(ApiModel):
    """문서에서 확인한 제조사·로봇 모델·매뉴얼 버전을 복수 값으로 보관한다."""

    manufacturers: list[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]] = Field(default_factory=list)
    robot_models: list[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]] = Field(default_factory=list)
    manual_versions: list[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]] = Field(default_factory=list)

    @field_validator("manufacturers", "robot_models", "manual_versions")
    @classmethod
    def remove_duplicate_values(cls, values: list[str]) -> list[str]:
        """대소문자가 다른 중복을 제거하고 문서에서 처음 확인한 표기와 순서를 유지한다."""
        unique_values = []
        seen = set()
        for value in values:
            key = value.casefold()
            if key not in seen:
                unique_values.append(value)
                seen.add(key)
        return unique_values


class EquipmentCatalogResponse(ApiModel):
    """등록 문서의 메타데이터에서 확인한 제조사·로봇 모델 목록을 담는다."""

    manufacturers: list[str] = Field(default_factory=list)
    robot_models: list[str] = Field(default_factory=list)


class ManualCreateResponse(ApiModel):
    """색인 완료한 매뉴얼의 식별자·청크 수·보관 경로와 자동 추출 정보를 담는다."""

    manual_id: UUID
    page_count: int = Field(ge=0, description="명시된 원문 페이지 수. 페이지 표식이 없으면 0")
    chunk_count: int = Field(ge=1)
    source_path: str
    jsonl_path: str
    metadata: ManualMetadata = Field(default_factory=ManualMetadata)


class ManualSummary(ApiModel):
    """등록되어 검색 대상에 포함된 매뉴얼의 목록 정보를 담는다."""

    manual_id: UUID
    title: str
    source_filename: str
    created_at: datetime


class ManualListResponse(ApiModel):
    """등록된 매뉴얼의 요약 목록을 담는다."""

    manuals: list[ManualSummary]


class ManualImportRequest(ApiModel):
    """데이터 폴더의 Markdown 파일 이름을 검증한다."""

    filename: str = Field(min_length=1)

    @field_validator("filename")
    @classmethod
    def validate_markdown_filename(cls, value: str) -> str:
        """업로드 경로를 제거하고 Markdown 확장자인 파일명을 확인한다."""
        return check_markdown_filename(value)


class ManualSource(ApiModel):
    """데이터 폴더의 Markdown 파일과 등록 여부를 담는다."""

    filename: str
    size_bytes: int = Field(ge=0)
    registered: bool


class ManualSourceListResponse(ApiModel):
    """데이터 폴더의 Markdown 파일 목록을 담는다."""

    sources: list[ManualSource]


class LLMProviderCredentials(ApiModel):
    """선택한 AI 제공자와 현재 요청에서만 사용할 API 키를 검증한다."""

    provider: Literal["openai", "anthropic", "gemini", "nvidia"]
    api_key: SecretStr | None = Field(default=None, repr=False)

    @field_validator("api_key")
    @classmethod
    def validate_api_key(cls, value: SecretStr | None) -> SecretStr | None:
        """명시적으로 입력한 API 키가 빈 문자열이나 공백이면 거부한다."""
        if value is not None and not value.get_secret_value().strip():
            raise ValueError("API 키를 입력해 주세요.")
        return value


class OpenAISelection(LLMProviderCredentials):
    """OpenAI 모델과 Responses API 전용 추론 옵션을 검증한다."""

    provider: Literal["openai"] = "openai"
    model: str = Field(min_length=1)
    reasoning_effort: Literal["none", "minimal", "low", "medium", "high", "xhigh", "max"] | None = None

    @model_validator(mode="after")
    def validate_model_options(self, info: ValidationInfo) -> "OpenAISelection":
        """조회한 모델 목록이 주어지면 모델 접근 권한과 전용 추론 수준을 확인한다."""
        if info.context and "models" in info.context:
            models = {option.id: option for option in info.context["models"]}
            if self.model not in models:
                raise ValueError("선택한 OpenAI 모델을 사용할 수 없습니다. 모델 목록을 새로 조회해 주세요.")
            if self.reasoning_effort is not None and self.reasoning_effort not in models[self.model].reasoning_efforts:
                raise ValueError("선택한 OpenAI 모델이 지원하는 추론 수준을 선택해 주세요.")
        return self


class AnthropicSelection(LLMProviderCredentials):
    """Claude 모델과 Messages API 전용 추론 옵션을 검증한다."""

    provider: Literal["anthropic"] = "anthropic"
    model: str = Field(min_length=1)
    effort: Literal["low", "medium", "high", "xhigh", "max"] | None = None

    @model_validator(mode="after")
    def validate_model_options(self, info: ValidationInfo) -> "AnthropicSelection":
        """조회한 모델 목록이 주어지면 모델 접근 권한과 Claude 추론 수준을 확인한다."""
        if info.context and "models" in info.context:
            models = {option.id: option for option in info.context["models"]}
            if self.model not in models:
                raise ValueError("선택한 Claude 모델을 사용할 수 없습니다. 모델 목록을 새로 조회해 주세요.")
            if self.effort is not None and self.effort not in models[self.model].efforts:
                raise ValueError("선택한 Claude 모델이 지원하는 추론 수준을 선택해 주세요.")
        return self


class GeminiSelection(LLMProviderCredentials):
    """Gemini 모델 선택을 검증한다. 추론 수준 옵션은 제공자 API가 선택지를 주지 않는다."""

    provider: Literal["gemini"] = "gemini"
    model: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_model_options(self, info: ValidationInfo) -> "GeminiSelection":
        """조회한 모델 목록이 주어지면 모델 접근 권한을 확인한다."""
        if info.context and "models" in info.context:
            models = {option.id: option for option in info.context["models"]}
            if self.model not in models:
                raise ValueError("선택한 Gemini 모델을 사용할 수 없습니다. 모델 목록을 새로 조회해 주세요.")
        return self


class NvidiaSelection(LLMProviderCredentials):
    """NVIDIA NIM 모델 선택을 검증한다. 추론 수준 옵션은 제공자 API가 선택지를 주지 않는다."""

    provider: Literal["nvidia"] = "nvidia"
    model: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_model_options(self, info: ValidationInfo) -> "NvidiaSelection":
        """조회한 모델 목록이 주어지면 모델 접근 권한을 확인한다."""
        if info.context and "models" in info.context:
            models = {option.id: option for option in info.context["models"]}
            if self.model not in models:
                raise ValueError("선택한 NVIDIA 모델을 사용할 수 없습니다. 모델 목록을 새로 조회해 주세요.")
        return self


LLMSelection = Annotated[
    OpenAISelection | AnthropicSelection | GeminiSelection | NvidiaSelection,
    Field(discriminator="provider"),
]


class OpenAIModelOption(ApiModel):
    """사용 가능한 OpenAI 모델과 해당 모델의 추론 수준 목록을 담는다."""

    provider: Literal["openai"] = "openai"
    id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    reasoning_efforts: list[Literal["none", "minimal", "low", "medium", "high", "xhigh", "max"]]


class AnthropicModelOption(ApiModel):
    """사용 가능한 Claude 모델과 API에서 확인한 추론 수준 목록을 담는다."""

    provider: Literal["anthropic"] = "anthropic"
    id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    efforts: list[Literal["low", "medium", "high", "xhigh", "max"]]


class GeminiModelOption(ApiModel):
    """사용 가능한 Gemini 모델을 담는다. 제공자가 추론 수준 선택지를 주지 않는다."""

    provider: Literal["gemini"] = "gemini"
    id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    efforts: list[Literal["low", "medium", "high", "xhigh", "max"]] = Field(default_factory=list)


class NvidiaModelOption(ApiModel):
    """사용 가능한 NVIDIA NIM 모델을 담는다. 제공자가 추론 수준 선택지를 주지 않는다."""

    provider: Literal["nvidia"] = "nvidia"
    id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    efforts: list[Literal["low", "medium", "high", "xhigh", "max"]] = Field(default_factory=list)


class LLMModelsResponse(ApiModel):
    """선택한 제공자의 모델 목록을 인증 정보 없이 반환한다."""

    provider: Literal["openai", "anthropic", "gemini", "nvidia"]
    models: list[Annotated[
        OpenAIModelOption | AnthropicModelOption | GeminiModelOption | NvidiaModelOption,
        Field(discriminator="provider"),
    ]]


class LLMProviderOption(ApiModel):
    """UI에 표시할 제공자 이름과 서버에 등록된 키의 유무를 담는다."""

    provider: Literal["openai", "anthropic", "gemini", "nvidia"]
    label: str = Field(min_length=1)
    configured: bool


class LLMProvidersResponse(ApiModel):
    """제공자 목록·등록 키의 초기 선택과 UI에서 복구할 수 있는 설정 오류를 담는다."""

    providers: list[LLMProviderOption]
    default_provider: Literal["openai", "anthropic", "gemini", "nvidia"] | None
    configuration_error: str | None = None


class QuestionRequest(ApiModel):
    """전체 매뉴얼에서 답변할 사용자 질문과 제공자별 AI 선택을 검증한다."""

    question: str = Field(min_length=1, description="사용자 질문")
    llm: LLMSelection | None = None
    session_id: UUID | None = Field(
        default=None,
        description="이어갈 대화 세션 식별자. 쿠키 세션보다 우선하며 없으면 새로 만든다",
    )


class Source(ApiModel):
    """답변 근거의 원문·청크 순서·위치와 문서에서 자동 추출한 장비 정보를 담는다."""

    manual_id: UUID
    chunk_id: UUID
    chunk_index: int | None = Field(default=None, ge=0)
    title: str
    page_number: int | None = Field(default=None, ge=1)
    section_path: list[str] = Field(default_factory=list)
    line_start: int | None = Field(default=None, ge=1)
    line_end: int | None = Field(default=None, ge=1)
    content: Annotated[str, StringConstraints(strip_whitespace=False, min_length=1)]
    metadata: ManualMetadata = Field(default_factory=ManualMetadata)

    @model_validator(mode="after")
    def validate_line_range(self) -> "Source":
        """Markdown 줄 출처를 시작·끝 쌍으로 받고 순서를 검증한다."""
        if (self.line_start is None) != (self.line_end is None):
            raise ValueError("줄 출처는 시작과 끝을 함께 지정해야 합니다.")
        if self.line_start is not None and self.line_end < self.line_start:
            raise ValueError("끝 줄 번호는 시작 줄 번호 이상이어야 합니다.")
        return self


class ManualChunk(Source):
    """JSONL 한 행과 검색 색인에 보관할 원문 청크와 메타데이터를 담는다."""

    chunk_index: int = Field(ge=0)
    block_type: Literal["text", "table", "code", "list"]
    source_filename: str


class RankedSource(ApiModel):
    """재정렬한 근거와 정규화한 관련도 점수를 담는다."""

    source: Source
    score: float = Field(ge=0, le=1, allow_nan_inf=False)


class RAGDecision(ApiModel):
    """근거 충분성·답변·재검색 또는 상충 출처를 동반한 확인 질문을 검증한다."""

    # 모델 출력은 신뢰할 수 없는 입력이므로 정의되지 않은 필드는 무시하고 필요한 계약만 검증한다.
    model_config = ConfigDict(extra="ignore")

    sufficient: bool
    answer: str | None = Field(..., min_length=1)
    source_ids: list[UUID]
    next_query: str | None = Field(..., min_length=1)
    clarification: str | None = Field(default=None, min_length=1)
    conflict_source_ids: list[UUID] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_decision(self) -> "RAGDecision":
        """충분한 답변·재검색·충돌 확인 질문을 함께 반환하지 않도록 일관성을 확인한다."""
        if len(self.source_ids) != len(set(self.source_ids)):
            raise ValueError("source_ids에는 중복된 출처를 지정할 수 없습니다.")
        if len(self.conflict_source_ids) != len(set(self.conflict_source_ids)):
            raise ValueError("conflict_source_ids에는 중복된 출처를 지정할 수 없습니다.")
        if self.sufficient:
            if self.answer is None or not self.source_ids:
                raise ValueError("근거가 충분하면 답변과 출처를 함께 제공해야 합니다.")
            if self.next_query is not None:
                raise ValueError("근거가 충분하면 추가 검색어는 null이어야 합니다.")
            if self.clarification is not None or self.conflict_source_ids:
                raise ValueError("근거가 충분하면 충돌 확인 질문과 출처를 지정할 수 없습니다.")
        elif self.answer is not None or self.source_ids:
            raise ValueError("근거가 부족하면 답변은 null이고 출처는 빈 목록이어야 합니다.")
        if self.clarification is not None:
            if len(self.conflict_source_ids) < 2 or self.next_query is not None:
                raise ValueError("충돌 확인 질문에는 서로 다른 출처가 둘 이상 필요하며 추가 검색어는 null이어야 합니다.")
        elif self.conflict_source_ids:
            raise ValueError("충돌 출처를 지정하면 확인 질문도 함께 반환해야 합니다.")
        return self


class QuestionResponse(ApiModel):
    """생성된 답변과 매뉴얼·일반 답변 구분 및 실제 근거 목록을 담는다."""

    answer: str
    answer_mode: Literal["manual", "general"]
    sources: list[Source]
    session_id: UUID | None = Field(
        default=None,
        description="답변이 저장된 대화 세션 식별자. 질문 API는 항상 채워 반환한다",
    )


class ConversationTurn(ApiModel):
    """대화의 원질문·독립 질문·답변과 근거 장비 정보를 저장하고 검증한다."""

    question: str = Field(min_length=1)
    resolved_question: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    source_metadata: list[ManualMetadata] = Field(default_factory=list)


class ConversationSummary(ApiModel):
    """대화 목록에 표시할 세션 요약을 담는다."""

    session_id: UUID
    title: str = Field(min_length=1, description="첫 질문을 그대로 사용한 세션 제목")
    turn_count: int = Field(ge=1)
    updated_at: datetime


class ConversationCreateResponse(ApiModel):
    """새로 만든 빈 대화 세션의 식별자를 담는다."""

    session_id: UUID


class ConversationListResponse(ApiModel):
    """보관 기간이 남은 대화 세션의 요약 목록을 담는다."""

    conversations: list[ConversationSummary]


class ConversationDetailResponse(ApiModel):
    """한 대화 세션의 전체 이력을 담는다."""

    session_id: UUID
    title: str = Field(min_length=1, description="첫 질문을 그대로 사용한 세션 제목")
    turns: list[ConversationTurn] = Field(min_length=1)


class LLMMessage(ApiModel):
    """AI 제공자와 무관한 텍스트 메시지의 역할과 본문을 검증한다."""

    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class LLMRequest(ApiModel):
    """공통 메시지 목록과 생성할 최대 토큰 수·응답 형식을 검증한다."""

    messages: list[LLMMessage] = Field(min_length=1)
    max_output_tokens: int = Field(default=1024, ge=1)
    response_format: Literal["text", "json"] = "text"


class LLMResponse(ApiModel):
    """제공자가 생성한 텍스트와 확인 가능한 토큰 사용량을 담는다."""

    text: str = Field(min_length=1)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)


class ErrorDetail(ApiModel):
    """오류를 구분하는 코드와 설명을 담는다."""

    code: str
    message: str


class ErrorResponse(ApiModel):
    """API 오류 응답의 공통 형식을 정의한다."""

    detail: ErrorDetail
