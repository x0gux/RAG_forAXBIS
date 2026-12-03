"""Gemini API로 공통 메시지의 모델 조회·답변 생성·입력 토큰 계산을 수행한다."""

from typing import Any

import httpx
from pydantic import SecretStr

from app.core.config import Settings, settings
from app.schemas import GeminiModelOption, GeminiSelection, LLMRequest, LLMResponse
from app.services import LLMConfigurationError, LLMServiceError

JSON_INSTRUCTIONS = "응답은 설명이나 Markdown 코드 블록 없이 유효한 JSON 객체 하나만 반환하세요."


def _headers(api_key: SecretStr) -> dict[str, str]:
    """키를 응답·로그에 남기지 않는 헤더 방식으로 전달한다."""
    return {"x-goog-api-key": api_key.get_secret_value()}


def _contents(request: LLMRequest) -> dict[str, Any]:
    """공통 메시지를 Gemini의 systemInstruction·user/model 역할로 바꾼다."""
    system_instructions = [message.content for message in request.messages if message.role == "system"]
    if request.response_format == "json":
        system_instructions.append(JSON_INSTRUCTIONS)
    payload: dict[str, Any] = {
        "contents": [
            {
                "role": "model" if message.role == "assistant" else "user",
                "parts": [{"text": message.content}],
            }
            for message in request.messages if message.role != "system"
        ]
    }
    if system_instructions:
        payload["systemInstruction"] = {"parts": [{"text": "\n\n".join(system_instructions)}]}
    return payload


def _error_detail(response: httpx.Response) -> str:
    """Google 오류 본문에서 원인 파악에 필요한 상태·안내만 골라 덧붙일 문구를 만든다."""
    try:
        error = response.json().get("error", {})
    except ValueError:
        return ""
    parts = [str(error.get(key, "")).strip() for key in ("status", "message")]
    parts = [part for part in parts if part]
    return " / ".join(parts)[:240]


def _request_json(
    method: str, url: str, api_key: SecretStr, body: dict[str, Any], *, config: Settings = settings,
) -> dict[str, Any]:
    """Gemini API를 호출하고 상태 코드별 안내로 실패를 전달한다."""
    reasons = {
        400: "요청 형식과 선택한 모델을 확인해 주세요.",
        401: "Gemini API 키 인증에 실패했습니다. 입력한 키를 확인해 주세요.",
        403: "Gemini API 키 또는 선택한 모델의 접근 권한을 확인해 주세요.",
        404: "Gemini 모델 또는 API 경로를 찾을 수 없습니다.",
        429: "Gemini API 요청 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.",
        500: "Gemini API 내부 오류입니다. 잠시 후 다시 시도해 주세요.",
        503: "Gemini API를 일시적으로 사용할 수 없습니다. 잠시 후 다시 시도해 주세요.",
    }
    try:
        response = httpx.request(
            method, url, json=body if method == "POST" else None,
            headers=_headers(api_key), timeout=config.llm_timeout,
        )
        response.raise_for_status()
    except httpx.TimeoutException:
        raise LLMServiceError(
            f"Gemini API 요청이 제한 시간({config.llm_timeout:g}초)을 초과했습니다."
        ) from None
    except httpx.HTTPError as exc:
        status = exc.response.status_code if getattr(exc, "response", None) is not None else None
        if status is None:
            raise LLMServiceError(
                "Gemini API에 연결하지 못했습니다. 네트워크·프록시·TLS 설정을 확인해 주세요."
            ) from None
        reason = reasons.get(status, "Gemini API가 요청을 처리하지 못했습니다.")
        # 오류 원문은 키나 질문 내용을 담지 않는 Google 표준 상태·메시지 필드만 추려 표시한다.
        detail = _error_detail(exc.response)
        suffix = f" ({detail})" if detail else ""
        raise LLMServiceError(
            f"Gemini API 요청에 실패했습니다. (HTTP {status}) {reason}{suffix}"
        ) from exc
    return response.json()


def list_gemini_models(
    api_key: SecretStr | None, *, config: Settings = settings,
) -> list[GeminiModelOption]:
    """키로 조회한 모델 중 답변 생성을 지원하는 모델만 선택지로 반환한다."""
    if api_key is None or not api_key.get_secret_value().strip():
        raise LLMConfigurationError("Gemini API 키를 입력해 주세요.")

    result = _request_json(
        "GET", f"{str(config.gemini_api_base_url).rstrip('/')}/models",
        api_key, {}, config=config,
    )
    models = []
    for model in result.get("models", []):
        name = str(model.get("name", ""))
        # 조회 응답의 식별자는 models/ 접두어를 붙이지만 호출할 때는 제외한다.
        identifier = name.removeprefix("models/")
        if "generateContent" in model.get("supportedGenerationMethods", []) and identifier:
            models.append(GeminiModelOption(
                id=identifier, label=model.get("displayName") or identifier,
            ))
    if not models:
        raise LLMServiceError("사용 가능한 Gemini 답변 생성 모델이 없습니다.")
    return models


def generate_gemini_text(
    request: LLMRequest, selection: GeminiSelection, *, config: Settings = settings,
) -> LLMResponse:
    """완료된 Gemini 응답의 텍스트·사용량을 공통 응답으로 검증한다."""
    base = str(config.gemini_api_base_url).rstrip("/")
    payload = _contents(request)
    payload["generationConfig"] = {
        "maxOutputTokens": request.max_output_tokens,
        **({"responseMimeType": "application/json"} if request.response_format == "json" else {}),
    }
    result = _request_json(
        "POST", f"{base}/models/{selection.model}:generateContent",
        selection.api_key, payload, config=config,
    )
    blocked = result.get("promptFeedback", {}).get("blockReason")
    candidates = result.get("candidates", [])
    finish_reason = candidates[0].get("finishReason") if candidates else None
    if blocked or not candidates or finish_reason not in (None, "STOP"):
        if finish_reason == "MAX_TOKENS":
            raise LLMServiceError(
                "Gemini 답변이 출력 토큰 한도에 막혀 완성되지 않았습니다. "
                "JSON의 출력 토큰 한도(rag_max_output_tokens)를 늘려 주세요."
            )
        raise LLMServiceError("Gemini 답변 생성이 완료되지 않았습니다.")
    text = "".join(
        part.get("text", "") for part in candidates[0].get("content", {}).get("parts", [])
    )
    if not text.strip():
        raise LLMServiceError("Gemini에서 유효한 답변을 받지 못했습니다.")
    usage = result.get("usageMetadata", {})
    return LLMResponse(
        text=text,
        input_tokens=usage.get("promptTokenCount"),
        output_tokens=usage.get("candidatesTokenCount"),
    )


def count_gemini_input_tokens(
    request: LLMRequest, selection: GeminiSelection, *, config: Settings = settings,
) -> int:
    """생성과 같은 입력의 토큰 수를 Gemini countTokens API로 계산한다."""
    base = str(config.gemini_api_base_url).rstrip("/")
    # countTokens는 생성 요청의 최상위 필드를 받지 않으므로 생성 본문을 요청 객체로 감싸 전달한다.
    # 입력 토큰 수는 출력 설정과 무관하므로 generationConfig는 생략한다.
    contents_request = _contents(request)
    body = {"generateContentRequest": {
        "model": f"models/{selection.model}",
        "contents": contents_request["contents"],
        **({
            "systemInstruction": contents_request["systemInstruction"]
        } if "systemInstruction" in contents_request else {}),
    }}
    result = _request_json(
        "POST", f"{base}/models/{selection.model}:countTokens",
        selection.api_key, body, config=config,
    )
    return result.get("totalTokens", 0)
