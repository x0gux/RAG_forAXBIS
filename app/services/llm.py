"""등록된 키와 질문별 선택으로 제공자·모델·전용 옵션을 연결한다."""

from typing import Annotated

from pydantic import Field, TypeAdapter, ValidationError

from app.core.config import Settings, settings
from app.schemas import (
    GeminiSelection,
    LLMModelsResponse,
    LLMProviderCredentials,
    LLMProviderOption,
    LLMProvidersResponse,
    LLMRequest,
    LLMResponse,
    LLMSelection,
    NvidiaSelection,
    OpenAISelection,
)
from app.services import LLMConfigurationError, LLMInputError, LLMServiceError
from app.services.anthropic_provider import (
    count_anthropic_input_tokens,
    generate_anthropic_text,
    list_anthropic_models,
)
from app.services.gemini_provider import (
    count_gemini_input_tokens,
    generate_gemini_text,
    list_gemini_models,
)
from app.services.nvidia_provider import (
    count_nvidia_input_tokens,
    generate_nvidia_text,
    list_nvidia_models,
)
from app.services.openai_provider import (
    count_openai_input_tokens,
    generate_openai_text,
    list_openai_models,
)

TOKEN_COUNT = TypeAdapter(Annotated[int, Field(strict=True, ge=0)])
SELECTION = TypeAdapter(LLMSelection)


def extract_json_object(text: str) -> str | None:
    """모델이 덧붙인 설명·코드 펜스 사이에서 첫 균형 잡힌 JSON 객체만 잘라낸다."""
    depth = 0
    start: int | None = None
    in_string = False
    escaped = False
    for index, character in enumerate(text):
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character == "{":
            if depth == 0:
                start = index
            depth += 1
        elif character == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start is not None:
                return text[start:index + 1]
    return None


def get_providers(*, config: Settings = settings) -> LLMProvidersResponse:
    """비밀값 없이 제공자별 등록 여부와 자동 선택할 제공자를 반환한다."""
    configuration_error = None
    try:
        keys = config.llm_api_keys
    except ValueError:
        keys = {}
        configuration_error = (
            "LLM_API_KEY의 제공자를 확인할 수 없습니다. UI에서 제공자를 선택하고 키를 입력해 주세요."
        )
    return LLMProvidersResponse(
        providers=[
            LLMProviderOption(provider="openai", label="OpenAI", configured="openai" in keys),
            LLMProviderOption(provider="anthropic", label="Claude", configured="anthropic" in keys),
            LLMProviderOption(provider="gemini", label="Gemini", configured="gemini" in keys),
            LLMProviderOption(provider="nvidia", label="NVIDIA", configured="nvidia" in keys),
        ],
        default_provider=next(iter(keys), None),
        configuration_error=configuration_error,
    )


def resolve_credentials(
    credentials: LLMProviderCredentials, *, config: Settings = settings,
) -> LLMProviderCredentials:
    """UI에서 입력한 키를 우선하고 미입력 시 해당 제공자에 등록된 키를 연결한다."""
    api_key = credentials.api_key
    if api_key is None:
        try:
            api_key = config.llm_api_keys.get(credentials.provider)
        except ValueError:
            raise LLMConfigurationError(
                "등록된 키의 제공자를 확인할 수 없습니다. 선택한 제공자의 API 키를 입력해 주세요."
            ) from None
    if api_key is None:
        raise LLMConfigurationError("선택한 제공자의 API 키를 입력해 주세요.")
    return credentials.model_copy(update={"api_key": api_key})


def list_models(
    credentials: LLMProviderCredentials, *, config: Settings = settings,
) -> LLMModelsResponse:
    """인증한 제공자에서 사용 가능한 텍스트 모델과 전용 선택 옵션을 조회한다."""
    credentials = resolve_credentials(credentials, config=config)
    if credentials.provider == "openai":
        models = list_openai_models(credentials.api_key, config=config)
    elif credentials.provider == "anthropic":
        models = list_anthropic_models(credentials.api_key, config=config)
    elif credentials.provider == "gemini":
        models = list_gemini_models(credentials.api_key, config=config)
    else:
        models = list_nvidia_models(credentials.api_key, config=config)
    return LLMModelsResponse(provider=credentials.provider, models=models)


def resolve_selection(
    selection: LLMSelection | None, *, config: Settings = settings,
) -> LLMSelection:
    """자동 선택 또는 UI 선택을 실제 모델 목록으로 검증하고 질문에 사용할 키를 확정한다."""
    if selection is None:
        provider = get_providers(config=config).default_provider
        if provider is None:
            raise LLMConfigurationError("UI에서 제공자를 선택하고 API 키를 연결해 주세요.")
        credentials = LLMProviderCredentials(provider=provider)
    else:
        credentials = LLMProviderCredentials(provider=selection.provider, api_key=selection.api_key)
    credentials = resolve_credentials(credentials, config=config)
    available = list_models(credentials, config=config)
    if not available.models:
        raise LLMServiceError("사용 가능한 답변 생성 모델이 없습니다.")
    if selection is None:
        values = {"provider": credentials.provider, "model": available.models[0].id}
    else:
        values = selection.model_dump()
    values["api_key"] = credentials.api_key
    try:
        result = SELECTION.validate_python(values, context={"models": available.models})
    except ValidationError as exc:
        messages = [error["msg"] for error in exc.errors(include_input=False, include_context=False)]
        raise LLMInputError(" / ".join(messages)) from None
    return result


def generate_text(
    request: LLMRequest, *, selection: LLMSelection | None = None, config: Settings = settings,
) -> LLMResponse:
    """질문의 제공자 전용 옵션으로 생성한 결과를 공통 응답 형식으로 검증한다."""
    if selection is None:
        selection = resolve_selection(None, config=config)
    if isinstance(selection, OpenAISelection):
        response = generate_openai_text(request, selection, config=config)
    elif isinstance(selection, GeminiSelection):
        response = generate_gemini_text(request, selection, config=config)
    elif isinstance(selection, NvidiaSelection):
        response = generate_nvidia_text(request, selection, config=config)
    else:
        response = generate_anthropic_text(request, selection, config=config)
    try:
        result = LLMResponse.model_validate(response)
    except ValidationError:
        raise LLMServiceError("AI에서 유효한 답변이나 토큰 사용량을 받지 못했습니다.") from None
    return result


def count_input_tokens(
    request: LLMRequest, *, selection: LLMSelection | None = None, config: Settings = settings,
) -> int:
    """생성과 동일한 질문별 선택으로 토큰을 계산하고 음수가 아닌 정수인지 검증한다."""
    if selection is None:
        selection = resolve_selection(None, config=config)
    if isinstance(selection, OpenAISelection):
        count = count_openai_input_tokens(request, selection, config=config)
    elif isinstance(selection, GeminiSelection):
        count = count_gemini_input_tokens(request, selection, config=config)
    elif isinstance(selection, NvidiaSelection):
        count = count_nvidia_input_tokens(request, selection, config=config)
    else:
        count = count_anthropic_input_tokens(request, selection, config=config)
    try:
        result = TOKEN_COUNT.validate_python(count)
    except ValidationError:
        raise LLMServiceError("AI에서 유효한 입력 토큰 수를 받지 못했습니다.") from None
    return result
