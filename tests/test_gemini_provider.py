"""네트워크나 실제 키 없이 Gemini 요청 구성과 실패 처리를 검증한다."""

import os
import unittest
from unittest.mock import MagicMock, patch

import httpx
from pydantic import SecretStr

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {
        "DATABASE_PASSWORD": "test-database-key",
        "POSTGRES_ADMIN_PASSWORD": "test-admin-key",
        "QDRANT_API_KEY": "test-vector-key",
        "LLM_API_KEY": "test-key",
    }),
):
    from app.core.config import Settings
    from app.schemas import GeminiSelection, LLMMessage, LLMRequest
    from app.services import LLMConfigurationError, LLMServiceError
    from app.services.gemini_provider import (
        count_gemini_input_tokens,
        generate_gemini_text,
        list_gemini_models,
    )


def http_response(payload: dict, status: int = 200) -> MagicMock:
    """상태 코드와 본문만 있는 가짜 Gemini 응답을 만든다."""
    response = MagicMock()
    response.status_code = status
    response.json.return_value = payload
    response.raise_for_status.return_value = None
    return response


class GeminiProviderTests(unittest.TestCase):
    """모델 조회 필터·생성 요청 구성·완료 검증·오류 변환을 확인한다."""

    def setUp(self) -> None:
        """가짜 설정과 키·요청을 준비한다."""
        self.key = SecretStr("offline-gemini-key")
        self.config = Settings(
            _env_file=None,
            gemini_api_base_url="https://gemini.invalid/v1beta",
            llm_timeout=15,
        )
        self.selection = GeminiSelection(model="gemini-test-flash", api_key=self.key)
        self.request = LLMRequest(
            messages=[
                LLMMessage(role="system", content="Answer in JSON using the manual."),
                LLMMessage(role="user", content="How is the port configured?"),
            ],
            max_output_tokens=256,
        )

    def test_model_list_keeps_generation_models_and_strips_prefix(self) -> None:
        """답변 생성을 지원하는 모델만 골라 접두어를 제거한 식별자로 반환한다."""
        payload = {"models": [
            {
                "name": "models/gemini-test-flash", "displayName": "Gemini Test Flash",
                "supportedGenerationMethods": ["generateContent", "countTokens"],
            },
            {
                "name": "models/gemini-test-lite", "displayName": "Gemini Test Lite",
                "supportedGenerationMethods": ["generateContent"],
            },
            {"name": "models/text-embedding-004", "supportedGenerationMethods": ["embedContent"]},
            {"name": "models/aqa", "supportedGenerationMethods": ["generateAnswer"]},
            {"name": "models/anonymous", "displayName": "No methods", "supportedGenerationMethods": []},
        ]}
        with patch(
            "app.services.gemini_provider.httpx.request",
            return_value=http_response(payload),
        ) as call:
            models = list_gemini_models(self.key, config=self.config)
        self.assertEqual(
            [(model.id, model.label) for model in models],
            [("gemini-test-flash", "Gemini Test Flash"), ("gemini-test-lite", "Gemini Test Lite")],
        )
        self.assertEqual(models[0].efforts, [])
        self.assertEqual(call.call_args.args[0], "GET")
        self.assertEqual(call.call_args.args[1], "https://gemini.invalid/v1beta/models")
        # 키는 URL이 아니라 헤더로만 전달된다.
        self.assertNotIn(self.key.get_secret_value(), call.call_args.args[1])
        self.assertEqual(
            call.call_args.kwargs["headers"]["x-goog-api-key"], self.key.get_secret_value(),
        )

    def test_generation_maps_roles_and_json_format(self) -> None:
        """시스템 지시를 모으고 JSON 형식에는 응답 MIME을 지정하며 출력 한도를 전달한다."""
        payload = {
            "candidates": [{
                "content": {"parts": [{"text": '{"answer": "Port 8500"}'}]},
                "finishReason": "STOP",
            }],
            "usageMetadata": {"promptTokenCount": 18, "candidatesTokenCount": 7},
        }
        with patch(
            "app.services.gemini_provider.httpx.request",
            return_value=http_response(payload),
        ) as call:
            request = self.request.model_copy(update={"response_format": "json"})
            result = generate_gemini_text(request, self.selection, config=self.config)
        self.assertEqual(result.text, '{"answer": "Port 8500"}')
        self.assertEqual((result.input_tokens, result.output_tokens), (18, 7))
        body = call.call_args.kwargs["json"]
        self.assertEqual(body["contents"], [
            {"role": "user", "parts": [{"text": "How is the port configured?"}]},
        ])
        self.assertIn("유효한 JSON 객체", body["systemInstruction"]["parts"][0]["text"])
        self.assertEqual(body["generationConfig"], {
            "maxOutputTokens": 256, "responseMimeType": "application/json",
        })

    def test_generation_joins_parts_and_accepts_missing_usage(self) -> None:
        """여러 부분의 텍스트를 이어 붙이고 사용량이 없어도 답변을 반환한다."""
        payload = {
            "candidates": [{
                "content": {"parts": [{"text": "First "}, {"text": "answer"}]},
                "finishReason": "STOP",
            }],
        }
        with patch(
            "app.services.gemini_provider.httpx.request", return_value=http_response(payload),
        ):
            result = generate_gemini_text(self.request, self.selection, config=self.config)
        self.assertEqual(result.text, "First answer")
        self.assertIsNone(result.input_tokens)
        self.assertIsNone(result.output_tokens)

    def test_incomplete_or_blocked_generation_is_rejected(self) -> None:
        """차단·미완료·빈 답변을 정상 답변으로 처리하지 않는다."""
        payloads = [
            {"promptFeedback": {"blockReason": "SAFETY"}, "candidates": []},
            {"candidates": [{"finishReason": "SAFETY", "content": {"parts": [{"text": "x"}]}}]},
            {"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "x"}]}}]},
            {"candidates": []},
            {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "  "}]}}]},
        ]
        for payload in payloads:
            with (
                self.subTest(payload=payload),
                patch(
                    "app.services.gemini_provider.httpx.request",
                    return_value=http_response(payload),
                ),
                self.assertRaises(LLMServiceError),
            ):
                generate_gemini_text(self.request, self.selection, config=self.config)

    def test_token_counting_wraps_the_generation_request(self) -> None:
        """countTokens가 생성 본문을 요청 객체로 감싸 받도록 호출하고 출력 설정은 생략한다."""
        with patch(
            "app.services.gemini_provider.httpx.request",
            return_value=http_response({"totalTokens": 42}),
        ) as call:
            tokens = count_gemini_input_tokens(self.request, self.selection, config=self.config)
        self.assertEqual(tokens, 42)
        self.assertIn(":countTokens", call.call_args.args[1])
        body = call.call_args.kwargs["json"]
        self.assertEqual(body["generateContentRequest"]["model"], "models/gemini-test-flash")
        self.assertEqual(body["generateContentRequest"]["contents"], [
            {"role": "user", "parts": [{"text": "How is the port configured?"}]},
        ])
        self.assertIn("systemInstruction", body["generateContentRequest"])
        self.assertNotIn("generationConfig", body)

    def test_output_limit_truncation_names_the_setting(self) -> None:
        """출력 한도로 잘린 답변은 한도 설정을 안내하는 오류로 전달한다."""
        payload = {
            "candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "{"}]}}],
        }
        with (
            patch("app.services.gemini_provider.httpx.request", return_value=http_response(payload)),
            self.assertRaises(LLMServiceError) as raised,
        ):
            generate_gemini_text(self.request, self.selection, config=self.config)
        self.assertIn("출력 토큰 한도", str(raised.exception))

    def test_errors_are_translated_without_exposing_secrets(self) -> None:
        """시간 초과·연결 실패·상태 오류를 키 노출 없이 안내로 바꾼다."""
        url = "https://gemini.invalid/v1beta/models"
        timeout = httpx.ReadTimeout("private-timeout")
        status_error = httpx.HTTPStatusError(
            "private-status", request=httpx.Request("POST", url),
            response=httpx.Response(429, request=httpx.Request("POST", url)),
        )
        connect_error = httpx.ConnectError("private-connect", request=httpx.Request("GET", url))
        cases = [
            (timeout, "제한 시간"),
            (status_error, "HTTP 429"),
            (connect_error, "연결하지 못했습니다"),
        ]
        for error, expected in cases:
            with (
                self.subTest(expected=expected),
                patch("app.services.gemini_provider.httpx.request", side_effect=error),
                self.assertRaises(LLMServiceError) as raised,
            ):
                list_gemini_models(self.key, config=self.config)
            self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
            self.assertTrue(raised.exception.__suppress_context__)

    def test_model_lookup_requires_an_explicit_key(self) -> None:
        """모델 조회도 다른 환경변수의 키로 자동 대체하지 않는다."""
        with (
            patch.dict(os.environ, {"GEMINI_API_KEY": "ambient-key-must-not-be-used"}),
            patch("app.services.gemini_provider.httpx.request") as call,
        ):
            for key in (None, SecretStr(""), SecretStr("   ")):
                with self.subTest(key=repr(key)), self.assertRaises(LLMConfigurationError):
                    list_gemini_models(key, config=self.config)
        call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
