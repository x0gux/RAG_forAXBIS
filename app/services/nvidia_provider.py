"""NVIDIA NIM(OpenAI 호환) API로 공통 메시지의 모델 조회·답변 생성·입력 토큰 추정을 수행한다."""

import tiktoken
from openai import OpenAI, OpenAIError
from pydantic import SecretStr

from app.core.config import Settings, settings
from app.schemas import LLMRequest, LLMResponse, NvidiaModelOption, NvidiaSelection
from app.services import LLMConfigurationError, LLMServiceError

JSON_INSTRUCTIONS = "응답은 설명이나 Markdown 코드 블록 없이 유효한 JSON 객체 하나만 반환하세요."


def _prepare_request(
    request: LLMRequest, selection, *, config: Settings = settings,
) -> tuple[OpenAI, list[dict[str, str]]]:
    """선택한 NIM 모델로 생성과 토큰 추정에 공통으로 쓸 메시지를 구성한다."""
    if selection.api_key is None or not selection.api_key.get_secret_value().strip():
        raise LLMConfigurationError("NVIDIA API 키를 입력해 주세요.")

    messages = [message.model_dump() for message in request.messages]
    if request.response_format == "json":
        # NIM의 JSON 응답 형식 지원은 모델마다 다르므로 지시와 검증으로 JSON 객체 계약을 지킨다.
        messages.append({"role": "system", "content": JSON_INSTRUCTIONS})
    client = OpenAI(
        api_key=selection.api_key.get_secret_value(),
        base_url=str(config.nvidia_api_base_url),
        timeout=config.llm_timeout,
        max_retries=0,
    )
    return client, messages


def list_nvidia_models(
    api_key: SecretStr | None, *, config: Settings = settings,
) -> list[NvidiaModelOption]:
    """키로 조회한 NIM 모델 목록을 선택지로 반환한다."""
    if api_key is None or not api_key.get_secret_value().strip():
        raise LLMConfigurationError("NVIDIA API 키를 입력해 주세요.")

    try:
        with OpenAI(
            api_key=api_key.get_secret_value(), base_url=str(config.nvidia_api_base_url),
            timeout=config.llm_timeout, max_retries=0,
        ) as client:
            available = [model.id for model in client.models.list()]
    except OpenAIError:
        raise LLMServiceError("NVIDIA 모델 목록을 불러오지 못했습니다. API 키와 연결을 확인해 주세요.") from None

    models = [NvidiaModelOption(id=model, label=model) for model in available if model]
    if not models:
        raise LLMServiceError("사용 가능한 NVIDIA 답변 생성 모델이 없습니다.")
    return models


def generate_nvidia_text(
    request: LLMRequest, selection: NvidiaSelection, *, config: Settings = settings,
) -> LLMResponse:
    """완료된 NIM 응답의 텍스트·사용량을 공통 응답으로 검증한다."""
    try:
        client, messages = _prepare_request(request, selection, config=config)
        with client:
            completion = client.chat.completions.create(
                model=selection.model, messages=messages,
                max_tokens=request.max_output_tokens,
            )
    except OpenAIError:
        raise LLMServiceError("NVIDIA 답변 생성 요청에 실패했습니다.") from None

    if not completion.choices or completion.choices[0].finish_reason != "stop":
        raise LLMServiceError("NVIDIA 답변 생성이 완료되지 않았습니다.")
    text = completion.choices[0].message.content or ""
    if not text.strip():
        raise LLMServiceError("NVIDIA에서 유효한 답변을 받지 못했습니다.")
    return LLMResponse(
        text=text,
        input_tokens=completion.usage.prompt_tokens if completion.usage else None,
        output_tokens=completion.usage.completion_tokens if completion.usage else None,
    )


def count_nvidia_input_tokens(
    request: LLMRequest, selection: NvidiaSelection, *, config: Settings = settings,
) -> int:
    """NIM에는 계산 API가 없어 생성과 같은 최종 메시지를 토크나이저로 근사한다."""
    try:
        _, messages = _prepare_request(request, selection, config=config)
        encoding = tiktoken.get_encoding("o200k_base")
        return sum(len(encoding.encode(message["content"])) for message in messages)
    except (KeyError, TypeError):
        raise LLMServiceError("NVIDIA 입력 토큰을 추정하지 못했습니다.") from None
