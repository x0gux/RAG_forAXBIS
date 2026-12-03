"""Claude Messages API로 공통 메시지의 답변 생성과 입력 토큰 계산을 수행한다."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pydantic import SecretStr, TypeAdapter
from pydantic_core import from_json

from app.core.config import Settings, settings
from app.schemas import AnthropicModelOption, AnthropicSelection, LLMRequest, LLMResponse
from app.services import LLMConfigurationError, LLMServiceError

if TYPE_CHECKING:
    from anthropic import Anthropic

JSON_OBJECT = TypeAdapter(dict[str, Any])
JSON_INSTRUCTIONS = "응답은 설명이나 Markdown 코드 블록 없이 유효한 JSON 객체 하나만 반환하세요."


def _prepare_request(
    request: LLMRequest, selection: AnthropicSelection, *, config: Settings = settings,
) -> tuple[Anthropic, dict[str, Any]]:
    """선택한 Claude 모델·옵션으로 생성과 토큰 계산에 공통으로 쓸 요청을 구성한다."""
    # 다른 제공자를 사용하는 서버가 시작할 때 Claude SDK까지 읽는 비용을 피한다.
    from anthropic import Anthropic

    if selection.api_key is None or not selection.api_key.get_secret_value().strip():
        raise LLMConfigurationError("Claude API 키를 입력해 주세요.")

    system_instructions = [
        message.content for message in request.messages if message.role == "system"
    ]
    if request.response_format == "json":
        # Claude의 구조화 출력은 명시적인 스키마가 필요하므로 공통 JSON 객체 계약은 지시와 검증으로 처리한다.
        system_instructions.append(JSON_INSTRUCTIONS)
    payload = {
        "model": selection.model,
        "messages": [
            message.model_dump() for message in request.messages if message.role != "system"
        ],
    }
    if selection.effort is not None:
        payload["output_config"] = {"effort": selection.effort}
    if system_instructions:
        payload["system"] = "\n\n".join(system_instructions)

    client = Anthropic(
        api_key=selection.api_key.get_secret_value(),
        base_url=str(config.anthropic_api_base_url),
        timeout=config.llm_timeout,
        max_retries=0,
    )
    return client, payload


def list_anthropic_models(
    api_key: SecretStr | None, *, config: Settings = settings,
) -> list[AnthropicModelOption]:
    """Claude API의 활성 모델과 모델마다 실제 지원하는 추론 수준을 조회한다."""
    from anthropic import Anthropic, AnthropicError

    if api_key is None or not api_key.get_secret_value().strip():
        raise LLMConfigurationError("Claude API 키를 입력해 주세요.")

    try:
        with Anthropic(
            api_key=api_key.get_secret_value(), base_url=str(config.anthropic_api_base_url),
            timeout=config.llm_timeout, max_retries=0,
        ) as client:
            available = list(client.models.list(lifecycle=["active"]))
    except AnthropicError:
        raise LLMServiceError("Claude 모델 목록을 불러오지 못했습니다. API 키와 연결을 확인해 주세요.") from None

    models = []
    # 같은 계열 안에서는 API의 최신순을 유지하고 일반 채팅에 적합한 Sonnet을 먼저 보여 준다.
    for model in sorted(available, key=lambda model: model.line != "sonnet"):
        efforts = []
        if model.capabilities is not None and model.capabilities.effort.supported:
            support = model.capabilities.effort.model_dump()
            efforts = [
                level for level in ("low", "medium", "high", "xhigh", "max")
                if support[level] is not None and support[level]["supported"]
            ]
        models.append(AnthropicModelOption(id=model.id, label=model.display_name, efforts=efforts))
    if not models:
        raise LLMServiceError("사용 가능한 Claude 모델이 없습니다.")
    return models


def generate_anthropic_text(
    request: LLMRequest, selection: AnthropicSelection, *, config: Settings = settings,
) -> LLMResponse:
    """완료된 Claude 응답의 텍스트·사용량을 공통 응답으로 검증하고 JSON 객체 계약을 확인한다."""
    from anthropic import AnthropicError

    try:
        client, payload = _prepare_request(request, selection, config=config)
        with client:
            response = client.messages.create(**payload, max_tokens=request.max_output_tokens)
    except AnthropicError:
        raise LLMServiceError("Claude 답변 생성 요청에 실패했습니다.") from None

    if response.stop_reason != "end_turn":
        raise LLMServiceError("Claude 답변 생성이 완료되지 않았습니다.")

    try:
        result = LLMResponse(
            text="".join(block.text for block in response.content if block.type == "text"),
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
        if request.response_format == "json":
            JSON_OBJECT.validate_python(from_json(result.text, allow_inf_nan=False))
    except ValueError:
        raise LLMServiceError("Claude에서 유효한 답변이나 토큰 사용량을 받지 못했습니다.") from None
    return result


def count_anthropic_input_tokens(
    request: LLMRequest, selection: AnthropicSelection, *, config: Settings = settings,
) -> int:
    """생성과 같은 입력의 토큰 수를 계산하고 API 상태·통신 실패를 비밀값 없이 구분한다."""
    from anthropic import AnthropicError, APIConnectionError, APIStatusError, APITimeoutError

    try:
        client, payload = _prepare_request(request, selection, config=config)
        with client:
            response = client.messages.count_tokens(**payload)
    except APITimeoutError:
        raise LLMServiceError(
            f"Claude 입력 토큰 계산 요청이 제한 시간({config.llm_timeout:g}초)을 초과했습니다."
        ) from None
    except APIConnectionError:
        raise LLMServiceError(
            "Claude 입력 토큰 계산 API에 연결하지 못했습니다. 네트워크·프록시·TLS 설정을 확인해 주세요."
        ) from None
    except APIStatusError as exc:
        reasons = {
            400: "요청 형식과 선택한 모델의 옵션을 확인해 주세요.",
            401: "Claude API 키 인증에 실패했습니다. 입력한 키를 확인해 주세요.",
            403: "Claude API 키 또는 선택한 모델의 접근 권한을 확인해 주세요.",
            404: "Claude 모델 또는 API 경로를 찾을 수 없습니다.",
            413: "입력 크기가 Claude API의 요청 한도를 초과했습니다.",
            429: "Claude API 요청 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.",
            500: "Claude API 내부 오류입니다. 잠시 후 다시 시도해 주세요.",
            502: "Claude API 게이트웨이 오류입니다. 잠시 후 다시 시도해 주세요.",
            503: "Claude API를 일시적으로 사용할 수 없습니다. 잠시 후 다시 시도해 주세요.",
            529: "Claude API가 과부하 상태입니다. 잠시 후 다시 시도해 주세요.",
        }
        reason = reasons.get(exc.status_code, "Claude API가 요청을 처리하지 못했습니다.")
        # 응답 원문은 키나 입력 내용을 포함할 수 있으므로 고정 안내를 고르는 데만 사용한다.
        error_message = str(exc).lower()
        if exc.status_code == 400 and any(
            phrase in error_message for phrase in ("credit balance", "spend limit", "usage limit", "credit limit")
        ):
            reason = "Claude API 계정의 크레딧 또는 사용 한도를 확인해 주세요."
        raise LLMServiceError(
            f"Claude 입력 토큰 계산 요청에 실패했습니다. (HTTP {exc.status_code}) {reason}"
        ) from None
    except AnthropicError:
        raise LLMServiceError("Claude 입력 토큰 계산 요청에 실패했습니다.") from None
    return response.input_tokens
