"""네트워크나 실제 키 없이 NVIDIA NIM 요청 구성과 실패 처리를 검증한다."""

import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from openai import OpenAIError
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
    from app.schemas import LLMMessage, LLMRequest, NvidiaSelection
    from app.services import LLMConfigurationError, LLMServiceError
    from app.services.nvidia_provider import (
        count_nvidia_input_tokens,
        generate_nvidia_text,
        list_nvidia_models,
    )


class NvidiaProviderTests(unittest.TestCase):
    """모델 조회·생성 요청 구성·완료 검증·토큰 추정·오류 변환을 확인한다."""

    def setUp(self) -> None:
        """가짜 설정과 SDK 클라이언트·응답을 준비한다."""
        self.key = SecretStr("offline-nvidia-key")
        self.config = Settings(
            _env_file=None,
            nvidia_api_base_url="https://nim.invalid/v1",
            llm_timeout=15,
        )
        self.selection = NvidiaSelection(model="nvidia-test-model", api_key=self.key)
        self.request = LLMRequest(
            messages=[
                LLMMessage(role="system", content="Answer using the manual."),
                LLMMessage(role="user", content="How is the port configured?"),
            ],
            max_output_tokens=256,
        )
        self.client = MagicMock()
        self.client.__enter__.return_value = self.client
        self.client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content="Answer"))],
            usage=SimpleNamespace(prompt_tokens=30, completion_tokens=8),
        )
        self.client.models.list.return_value = [
            SimpleNamespace(id="nvidia-test-model"), SimpleNamespace(id="other-test-model"),
        ]

    def test_generation_maps_messages_and_omits_json_response_format(self) -> None:
        """공통 메시지를 그대로 전달하고 JSON 형식은 지시문으로만 계약을 지킨다."""
        with (
            patch("app.services.nvidia_provider.OpenAI", return_value=self.client) as sdk,
            patch("app.services.nvidia_provider.tiktoken") as tokenizer,
        ):
            tokenizer.get_encoding.return_value.encode = lambda text: [0] * len(text.split())
            request = self.request.model_copy(update={"response_format": "json"})
            result = generate_nvidia_text(request, self.selection, config=self.config)
            tokens = count_nvidia_input_tokens(request, self.selection, config=self.config)
        payload = self.client.chat.completions.create.call_args.kwargs
        self.assertEqual(payload["model"], "nvidia-test-model")
        self.assertEqual(payload["max_tokens"], 256)
        self.assertEqual([message["role"] for message in payload["messages"]], ["system", "user", "system"])
        self.assertIn("유효한 JSON 객체", payload["messages"][-1]["content"])
        self.assertNotIn("response_format", payload)
        self.assertEqual((result.text, result.input_tokens, result.output_tokens), ("Answer", 30, 8))
        expected = sum(len(message["content"].split()) for message in payload["messages"])
        self.assertEqual(tokens, expected)
        sdk.assert_called_with(
            api_key=self.key.get_secret_value(),
            base_url=str(self.config.nvidia_api_base_url),
            timeout=15, max_retries=0,
        )

    def test_model_list_returns_the_published_models(self) -> None:
        """키로 조회한 모델을 추론 수준 선택지 없이 그대로 반환한다."""
        with patch("app.services.nvidia_provider.OpenAI", return_value=self.client) as sdk:
            models = list_nvidia_models(self.key, config=self.config)
        self.assertEqual([model.id for model in models], ["nvidia-test-model", "other-test-model"])
        for model in models:
            self.assertEqual(model.efforts, [])
        sdk.assert_called_once_with(
            api_key=self.key.get_secret_value(), base_url=str(self.config.nvidia_api_base_url),
            timeout=15, max_retries=0,
        )
        self.client.__exit__.assert_called_once()

    def test_incomplete_or_empty_generation_is_rejected(self) -> None:
        """미완료·빈 본문 응답을 정상 답변으로 처리하지 않는다."""
        responses = [
            SimpleNamespace(choices=[], usage=None),
            SimpleNamespace(
                choices=[SimpleNamespace(finish_reason="length", message=SimpleNamespace(content="x"))],
                usage=None,
            ),
            SimpleNamespace(
                choices=[SimpleNamespace(finish_reason="content_filter", message=SimpleNamespace(content="x"))],
                usage=None,
            ),
            SimpleNamespace(
                choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content="  "))],
                usage=None,
            ),
        ]
        with patch("app.services.nvidia_provider.OpenAI", return_value=self.client):
            for response in responses:
                with self.subTest(response=response):
                    self.client.chat.completions.create.return_value = response
                    with self.assertRaises(LLMServiceError):
                        generate_nvidia_text(self.request, self.selection, config=self.config)

    def test_generation_accepts_unavailable_usage(self) -> None:
        """사용량 정보가 없는 완료 응답은 확인된 텍스트만 반환한다."""
        self.client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content="Answer"))],
            usage=None,
        )
        with patch("app.services.nvidia_provider.OpenAI", return_value=self.client):
            result = generate_nvidia_text(self.request, self.selection, config=self.config)
        self.assertEqual(result.text, "Answer")
        self.assertIsNone(result.input_tokens)
        self.assertIsNone(result.output_tokens)

    def test_sdk_errors_are_safe_and_close_the_client(self) -> None:
        """SDK 오류의 원문·키를 숨기고 클라이언트를 종료하며 실패를 명시한다."""
        for operation, endpoint in (
            (generate_nvidia_text, self.client.chat.completions.create),
            (list_nvidia_models, self.client.models.list),
        ):
            with (
                self.subTest(operation=operation.__name__),
                patch("app.services.nvidia_provider.OpenAI", return_value=self.client),
            ):
                endpoint.side_effect = OpenAIError("Private response: " + self.key.get_secret_value())
                with self.assertRaises(LLMServiceError) as raised:
                    if operation is list_nvidia_models:
                        operation(self.key, config=self.config)
                    else:
                        operation(self.request, self.selection, config=self.config)
                self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
                self.assertTrue(raised.exception.__suppress_context__)

    def test_model_lookup_requires_an_explicit_key(self) -> None:
        """모델 조회도 다른 환경변수의 키로 자동 대체하지 않는다."""
        with (
            patch.dict(os.environ, {"NVIDIA_API_KEY": "ambient-key-must-not-be-used"}),
            patch("app.services.nvidia_provider.OpenAI") as sdk,
        ):
            for key in (None, SecretStr(""), SecretStr("   ")):
                with self.subTest(key=repr(key)), self.assertRaises(LLMConfigurationError):
                    list_nvidia_models(key, config=self.config)
        sdk.assert_not_called()


if __name__ == "__main__":
    unittest.main()
