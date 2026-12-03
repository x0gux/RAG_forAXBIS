"""실제 키나 외부 호출 없이 자동 선택과 질문별 제공자 옵션을 검증한다."""

import os
import unittest
from unittest.mock import patch

from pydantic import SecretStr, ValidationError

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "sk-offline-key"}),
):
    from app.core.config import Settings
    from app.schemas import (
        AnthropicModelOption,
        AnthropicSelection,
        LLMMessage,
        LLMProviderCredentials,
        LLMRequest,
        LLMResponse,
        OpenAIModelOption,
        OpenAISelection,
        QuestionRequest,
    )
    from app.services import LLMConfigurationError, LLMInputError, LLMServiceError, llm


class CommonLLMTests(unittest.TestCase):
    """자동 기본값·제공자별 검증·요청 격리와 비밀값 보호를 확인한다."""

    def setUp(self) -> None:
        """등록 키를 격리하고 테스트 모델 및 공통 메시지를 준비한다."""
        self.config = Settings(
            _env_file=None, llm_api_key=None, openai_api_key=None, anthropic_api_key=None,
            gemini_api_key=None, nvidia_api_key=None,
        )
        self.request = LLMRequest(messages=[LLMMessage(role="user", content="Explain the manual.")])
        self.openai = OpenAISelection(model="offline-openai", api_key="sk-ui-openai", reasoning_effort="low")
        self.claude = AnthropicSelection(model="offline-claude", api_key="sk-ant-ui-claude", effort="medium")
        self.openai_models = [OpenAIModelOption(
            id=self.openai.model, label="Offline OpenAI", reasoning_efforts=["low", "high"],
        )]
        self.claude_models = [AnthropicModelOption(
            id=self.claude.model, label="Offline Claude", efforts=["low", "medium"],
        )]

    def test_registered_key_selects_provider_without_exposing_credentials(self) -> None:
        """기존 Claude 키로 초기 제공자를 판별하고 응답에는 등록 여부만 포함한다."""
        config = self.config.model_copy(update={"llm_api_key": SecretStr("sk-ant-private-key")})
        result = llm.get_providers(config=config)
        self.assertEqual(result.default_provider, "anthropic")
        self.assertEqual([item.provider for item in result.providers if item.configured], ["anthropic"])
        self.assertNotIn("sk-ant-private-key", result.model_dump_json())
        self.assertIsNone(llm.get_providers(config=self.config).default_provider)

    def test_input_key_wins_and_never_crosses_providers(self) -> None:
        """UI 키를 우선하고 다른 제공자의 등록 키를 가져오지 않는다."""
        config = self.config.model_copy(update={"openai_api_key": SecretStr("sk-stored-key")})
        with patch.object(llm, "list_openai_models", return_value=self.openai_models) as models:
            result = llm.list_models(LLMProviderCredentials(
                provider="openai", api_key=self.openai.api_key,
            ), config=config)
        models.assert_called_once_with(self.openai.api_key, config=config)
        self.assertNotIn("sk-ui-openai", result.model_dump_json())
        with patch.object(llm, "list_anthropic_models") as models, self.assertRaises(LLMConfigurationError):
            llm.list_models(LLMProviderCredentials(provider="anthropic"), config=config)
        models.assert_not_called()

    def test_automatic_selection_uses_available_model_and_provider_default_effort(self) -> None:
        """질문에 AI 선택이 없으면 등록된 키의 첫 사용 가능 모델과 자동 추론을 선택한다."""
        config = self.config.model_copy(update={"anthropic_api_key": self.claude.api_key})
        with patch.object(llm, "list_anthropic_models", return_value=self.claude_models):
            selected = llm.resolve_selection(None, config=config)
        self.assertEqual(selected.provider, "anthropic")
        self.assertEqual(selected.model, self.claude.model)
        self.assertEqual(selected.api_key, self.claude.api_key)
        self.assertIsNone(selected.effort)

    def test_unknown_models_and_unsupported_efforts_are_input_errors(self) -> None:
        """조회 목록에 없는 모델과 제공 모델의 미지원 옵션을 생성 전에 거부한다."""
        for selection in (
            self.openai.model_copy(update={"model": "unavailable-model"}),
            self.openai.model_copy(update={"reasoning_effort": "max"}),
            self.claude.model_copy(update={"effort": "max"}),
        ):
            with (
                self.subTest(provider=selection.provider, model=selection.model),
                patch.object(llm, "list_openai_models", return_value=self.openai_models),
                patch.object(llm, "list_anthropic_models", return_value=self.claude_models),
                self.assertRaises(LLMInputError) as raised,
            ):
                llm.resolve_selection(selection, config=self.config)
            self.assertNotIn(selection.api_key.get_secret_value(), str(raised.exception))

    def test_generation_and_count_keep_the_request_selection(self) -> None:
        """토큰 계산과 생성이 같은 선택을 사용하고 다른 요청의 모델·키와 섞이지 않는다."""
        for selection, generation, counter in (
            (self.openai, "generate_openai_text", "count_openai_input_tokens"),
            (self.claude, "generate_anthropic_text", "count_anthropic_input_tokens"),
        ):
            with (
                self.subTest(provider=selection.provider),
                patch.object(llm, generation, return_value=LLMResponse(text="Offline answer")) as generate,
                patch.object(llm, counter, return_value=42) as count,
                patch.object(llm, "resolve_selection") as resolve,
            ):
                self.assertEqual(llm.generate_text(self.request, selection=selection, config=self.config).text, "Offline answer")
                self.assertEqual(llm.count_input_tokens(self.request, selection=selection, config=self.config), 42)
            generate.assert_called_once_with(self.request, selection, config=self.config)
            count.assert_called_once_with(self.request, selection, config=self.config)
            resolve.assert_not_called()

    def test_missing_or_unknown_registered_key_cannot_call_a_provider(self) -> None:
        """누락되거나 판별 불가능한 등록 키를 다른 제공자로 대체하지 않는다."""
        for key in (None, SecretStr("unknown-private-key")):
            config = self.config.model_copy(update={"llm_api_key": key})
            with self.subTest(key=repr(key)), self.assertRaises(LLMConfigurationError):
                llm.resolve_selection(None, config=config)

    def test_invalid_results_are_rejected_without_exposing_provider_content(self) -> None:
        """잘못된 생성 결과와 토큰 수의 원문을 오류 메시지에서 숨긴다."""
        for operation, endpoint, invalid in (
            (llm.generate_text, "generate_openai_text", {"text": "private-output", "input_tokens": -1}),
            *[(llm.count_input_tokens, "count_openai_input_tokens", value) for value in (-1, 1.5, "42", True, None)],
        ):
            with (
                self.subTest(operation=operation.__name__, invalid=invalid),
                patch.object(llm, endpoint, return_value=invalid),
                self.assertRaises(LLMServiceError) as raised,
            ):
                operation(self.request, selection=self.openai, config=self.config)
            self.assertNotIn("private-output", str(raised.exception))

    def test_provider_errors_propagate_and_zero_tokens_are_valid(self) -> None:
        """실제 처리 실패는 보존하고 정상적인 토큰 수 0을 허용한다."""
        error = TimeoutError("Offline provider failure")
        with (
            patch.object(llm, "generate_anthropic_text", side_effect=error),
            self.assertRaises(TimeoutError) as raised,
        ):
            llm.generate_text(self.request, selection=self.claude, config=self.config)
        self.assertIs(raised.exception, error)
        with patch.object(llm, "count_anthropic_input_tokens", return_value=0):
            self.assertEqual(llm.count_input_tokens(self.request, selection=self.claude, config=self.config), 0)

    def test_provider_options_are_not_interchangeable_and_keys_are_masked(self) -> None:
        """제공자별 옵션 이름을 구분하고 키가 모델 표현과 직렬화에 노출되지 않게 한다."""
        for selection, wrong_field in ((self.openai, "effort"), (self.claude, "reasoning_effort")):
            with self.subTest(provider=selection.provider), self.assertRaises(ValidationError):
                QuestionRequest(question="Explain", llm={**selection.model_dump(), wrong_field: "low"})
            self.assertNotIn(selection.api_key.get_secret_value(), repr(selection))
            self.assertNotIn(selection.api_key.get_secret_value(), selection.model_dump_json())


if __name__ == "__main__":
    unittest.main()
