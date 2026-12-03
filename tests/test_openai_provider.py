"""네트워크나 실제 키 없이 OpenAI 요청 구성과 실패 처리를 검증한다."""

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
    from app.schemas import LLMMessage, LLMRequest, OpenAISelection
    from app.services import LLMConfigurationError, LLMServiceError
    from app.services.openai_provider import (
        count_openai_input_tokens,
        generate_openai_text,
        list_openai_models,
    )


class OpenAIProviderTests(unittest.TestCase):
    """생성·토큰 계산의 요청 일치와 인증·완료 상태·오류 변환을 확인한다."""

    def setUp(self) -> None:
        """가짜 설정과 SDK 클라이언트·응답을 준비한다."""
        self.key = SecretStr("offline-provider-key")
        self.config = Settings(
            _env_file=None,
            openai_api_base_url="https://api.invalid/v1",
            llm_timeout=15,
        )
        self.selection = OpenAISelection(
            model="offline-test-model", api_key=self.key, reasoning_effort="medium",
        )
        self.request = LLMRequest(
            messages=[
                LLMMessage(role="system", content="Answer in JSON using the manual."),
                LLMMessage(role="user", content="How is the port configured?"),
            ],
            max_output_tokens=256,
        )
        self.client = MagicMock()
        self.client.__enter__.return_value = self.client
        self.client.responses.create.return_value = SimpleNamespace(
            status="completed", output_text="Manual answer",
            usage=SimpleNamespace(input_tokens=42, output_tokens=12),
        )
        self.client.responses.input_tokens.count.return_value = SimpleNamespace(input_tokens=42)

    def test_generation_and_count_use_the_same_input(self) -> None:
        """본문·모델·추론 설정·응답 형식이 같고 생성에만 출력 한도가 전달되는지 확인한다."""
        for output_format, api_format in (("text", "text"), ("json", "json_object")):
            with (
                self.subTest(output_format=output_format),
                patch("app.services.openai_provider.OpenAI", return_value=self.client) as sdk,
            ):
                request = self.request.model_copy(update={"response_format": output_format})
                result = generate_openai_text(request, self.selection, config=self.config)
                tokens = count_openai_input_tokens(request, self.selection, config=self.config)
                expected = {
                    "model": "offline-test-model",
                    "input": [message.model_dump() for message in request.messages],
                    "reasoning": {"effort": "medium"},
                    "text": {"format": {"type": api_format}},
                }
                self.client.responses.create.assert_called_with(
                    **expected, max_output_tokens=256,
                )
                self.client.responses.input_tokens.count.assert_called_with(**expected)
                self.assertEqual(result.text, "Manual answer")
                self.assertEqual((result.input_tokens, result.output_tokens), (42, 12))
                self.assertEqual(tokens, 42)
                self.assertEqual(sdk.call_count, 2)
                sdk.assert_called_with(
                    api_key=self.key.get_secret_value(),
                    base_url=str(self.config.openai_api_base_url),
                    timeout=15,
                    max_retries=0,
                )
        self.assertEqual(self.client.__exit__.call_count, 4)

    def test_missing_key_never_uses_ambient_openai_key(self) -> None:
        """전용 키가 없으면 다른 환경변수의 키로 SDK를 초기화하지 않는다."""
        with (
            patch.dict(os.environ, {"OPENAI_API_KEY": "ambient-key-must-not-be-used"}),
            patch("app.services.openai_provider.OpenAI") as sdk,
        ):
            for operation in (generate_openai_text, count_openai_input_tokens):
                for key in (None, SecretStr(""), SecretStr("   ")):
                    with (
                        self.subTest(operation=operation.__name__, key=repr(key)),
                        self.assertRaises(LLMConfigurationError),
                    ):
                        operation(
                            self.request, self.selection.model_copy(update={"api_key": key}),
                            config=self.config,
                        )
            sdk.assert_not_called()

    def test_incomplete_or_invalid_generation_is_rejected(self) -> None:
        """미완료 응답·빈 본문·잘못된 사용량을 정상 답변으로 처리하지 않는다."""
        responses = [
            SimpleNamespace(status=status, output_text="Partial answer", usage=None)
            for status in ("incomplete", "failed", "cancelled", "in_progress", None)
        ] + [
            SimpleNamespace(status="completed", output_text=text, usage=None)
            for text in ("", "   ")
        ] + [
            SimpleNamespace(
                status="completed", output_text="Answer",
                usage=SimpleNamespace(input_tokens=-1, output_tokens=2),
            ),
        ]
        with (
            patch("app.services.openai_provider.OpenAI", return_value=self.client),
        ):
            for response in responses:
                with self.subTest(response=response):
                    self.client.responses.create.return_value = response
                    with self.assertRaises(LLMServiceError):
                        generate_openai_text(self.request, self.selection, config=self.config)

    def test_generation_accepts_unavailable_usage(self) -> None:
        """사용량 정보가 없는 완료 응답은 확인된 텍스트만 반환한다."""
        self.client.responses.create.return_value.usage = None
        with (
            patch("app.services.openai_provider.OpenAI", return_value=self.client),
        ):
            result = generate_openai_text(self.request, self.selection, config=self.config)
        self.assertIsNone(result.input_tokens)
        self.assertIsNone(result.output_tokens)

    def test_sdk_errors_are_safe_and_close_the_client(self) -> None:
        """SDK 오류의 원문·키를 숨기고 클라이언트를 종료하며 실패를 명시한다."""
        for operation, endpoint in (
            (generate_openai_text, self.client.responses.create),
            (count_openai_input_tokens, self.client.responses.input_tokens.count),
        ):
            with (
                self.subTest(operation=operation.__name__),
                patch("app.services.openai_provider.OpenAI", return_value=self.client),
            ):
                endpoint.side_effect = OpenAIError("Private response: " + self.key.get_secret_value())
                with self.assertRaises(LLMServiceError) as raised:
                    operation(self.request, self.selection, config=self.config)
                self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
                self.assertIsNone(raised.exception.__cause__)
                self.assertTrue(raised.exception.__suppress_context__)
        self.assertEqual(self.client.__exit__.call_count, 2)

    def test_automatic_effort_is_omitted_in_both_operations(self) -> None:
        """자동 추론 수준은 값을 임의 지정하지 않고 모델의 기본 동작을 사용한다."""
        selection = self.selection.model_copy(update={"reasoning_effort": None})
        with patch("app.services.openai_provider.OpenAI", return_value=self.client):
            generate_openai_text(self.request, selection, config=self.config)
            count_openai_input_tokens(self.request, selection, config=self.config)
        self.assertNotIn("reasoning", self.client.responses.create.call_args.kwargs)
        self.assertNotIn("reasoning", self.client.responses.input_tokens.count.call_args.kwargs)

    def test_model_list_keeps_only_chat_models_from_the_api(self) -> None:
        """API가 반환한 모델 중 채팅에 쓰일 이름만 표준 추론 수준 선택지로 반환한다."""
        self.client.models.list.return_value = [
            SimpleNamespace(id="text-embedding-3-small"),
            SimpleNamespace(id="dall-e-3"),
            SimpleNamespace(id="tts-1"),
            SimpleNamespace(id="whisper-1"),
            SimpleNamespace(id="gpt-4o-mini"),
            SimpleNamespace(id="o3-mini"),
            SimpleNamespace(id="chatgpt-4o-latest"),
        ]
        with patch("app.services.openai_provider.OpenAI", return_value=self.client) as sdk:
            models = list_openai_models(self.key, config=self.config)
        self.assertEqual(
            [model.id for model in models], ["gpt-4o-mini", "o3-mini", "chatgpt-4o-latest"],
        )
        for model in models:
            self.assertEqual(model.reasoning_efforts, ["minimal", "low", "medium", "high"])
        sdk.assert_called_once_with(
            api_key=self.key.get_secret_value(), base_url=str(self.config.openai_api_base_url),
            timeout=15, max_retries=0,
        )
        self.client.__exit__.assert_called_once()

    def test_unavailable_model_list_is_an_explicit_error(self) -> None:
        """지원 모델이 없거나 조회가 실패하면 대체 목록을 만들지 않고 오류를 전달한다."""
        with patch("app.services.openai_provider.OpenAI", return_value=self.client):
            self.client.models.list.return_value = [SimpleNamespace(id="unknown-test-model")]
            with self.assertRaises(LLMServiceError):
                list_openai_models(self.key, config=self.config)
            self.client.models.list.side_effect = OpenAIError(self.key.get_secret_value())
            with self.assertRaises(LLMServiceError) as raised:
                list_openai_models(self.key, config=self.config)
        self.assertNotIn(self.key.get_secret_value(), str(raised.exception))

    def test_model_lookup_requires_an_explicit_key(self) -> None:
        """모델 조회도 SDK의 외부 인증으로 자동 대체하지 않는다."""
        with patch("app.services.openai_provider.OpenAI") as sdk:
            for key in (None, SecretStr(""), SecretStr("   ")):
                with self.subTest(key=repr(key)), self.assertRaises(LLMConfigurationError):
                    list_openai_models(key, config=self.config)
        sdk.assert_not_called()


if __name__ == "__main__":
    unittest.main()
