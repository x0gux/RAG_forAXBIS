"""OpenAI Responses API로 공통 메시지의 답변 생성과 정확한 입력 토큰 계산을 수행한다."""

from typing import Any

from openai import OpenAI, OpenAIError
from pydantic import SecretStr, ValidationError

from app.core.config import Settings, settings
from app.schemas import LLMRequest, LLMResponse, OpenAIModelOption, OpenAISelection
from app.services import LLMConfigurationError, LLMServiceError


def _prepare_request(
    request: LLMRequest, selection: OpenAISelection, *, config: Settings = settings,
) -> tuple[OpenAI, dict[str, Any]]:
    """선택한 OpenAI 모델·옵션으로 생성과 토큰 계산에 공통으로 쓸 요청을 구성한다."""
    if selection.api_key is None or not selection.api_key.get_secret_value().strip():
        raise LLMConfigurationError("OpenAI API 키를 입력해 주세요.")

    client = OpenAI(
        api_key=selection.api_key.get_secret_value(),
        base_url=str(config.openai_api_base_url),
        timeout=config.llm_timeout,
        max_retries=0,
    )
    payload = {
        "model": selection.model,
        "input": [message.model_dump() for message in request.messages],
        "text": {"format": {"type": "json_object" if request.response_format == "json" else "text"}},
    }
    if selection.reasoning_effort is not None:
        payload["reasoning"] = {"effort": selection.reasoning_effort}
    return client, payload


def list_openai_models(
    api_key: SecretStr | None, *, config: Settings = settings,
) -> list[OpenAIModelOption]:
    """API에서 사용 가능한 모델과 검증된 Responses 모델 목록을 대조해 선택지를 반환한다."""
    if api_key is None or not api_key.get_secret_value().strip():
        raise LLMConfigurationError("OpenAI API 키를 입력해 주세요.")

    try:
        with OpenAI(
            api_key=api_key.get_secret_value(), base_url=str(config.openai_api_base_url),
            timeout=config.llm_timeout, max_retries=0,
        ) as client:
            available = {model.id for model in client.models.list()}
    except OpenAIError:
        raise LLMServiceError("OpenAI 모델 목록을 불러오지 못했습니다. API 키와 연결을 확인해 주세요.") from None

    # OpenAI 모델 조회는 추론 옵션이나 Responses 지원 정보를 제공하지 않는다.
    models = [
        OpenAIModelOption(id=model, label=model, reasoning_efforts=efforts)
        for model, efforts in config.openai_models.items() if model in available
    ]
    if not models:
        raise LLMServiceError("사용 가능한 OpenAI Responses 모델이 없습니다.")
    return models


def generate_openai_text(
    request: LLMRequest, selection: OpenAISelection, *, config: Settings = settings,
) -> LLMResponse:
    """완료된 OpenAI 응답에서 텍스트와 토큰 사용량을 읽고 공통 응답으로 검증한다."""
    try:
        client, payload = _prepare_request(request, selection, config=config)
        with client:
            response = client.responses.create(
                **payload, max_output_tokens=request.max_output_tokens,
            )
    except OpenAIError:
        raise LLMServiceError("OpenAI 답변 생성 요청에 실패했습니다.") from None

    if response.status != "completed":
        raise LLMServiceError("OpenAI 답변 생성이 완료되지 않았습니다.")

    try:
        result = LLMResponse(
            text=response.output_text,
            input_tokens=response.usage.input_tokens if response.usage else None,
            output_tokens=response.usage.output_tokens if response.usage else None,
        )
    except ValidationError:
        raise LLMServiceError("OpenAI에서 유효한 답변이나 토큰 사용량을 받지 못했습니다.") from None
    return result


def count_openai_input_tokens(
    request: LLMRequest, selection: OpenAISelection, *, config: Settings = settings,
) -> int:
    """답변 생성과 동일한 입력·모델·응답 형식의 정확한 토큰 수를 OpenAI에서 계산한다."""
    try:
        client, payload = _prepare_request(request, selection, config=config)
        with client:
            response = client.responses.input_tokens.count(**payload)
    except OpenAIError:
        raise LLMServiceError("OpenAI 입력 토큰 계산 요청에 실패했습니다.") from None
    return response.input_tokens
