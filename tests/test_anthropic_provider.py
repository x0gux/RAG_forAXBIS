"""실제 키나 네트워크 없이 Claude 메시지 변환과 SDK 호출 계약을 검증한다."""

import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import httpx2
from anthropic import Anthropic, AnthropicError, APIConnectionError, APIStatusError, APITimeoutError
from anthropic.types import EffortCapability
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
    from app.schemas import AnthropicSelection, LLMMessage, LLMRequest
    from app.services import LLMConfigurationError, LLMServiceError
    from app.services.anthropic_provider import (
        count_anthropic_input_tokens,
        generate_anthropic_text,
        list_anthropic_models,
    )


class AnthropicProviderTests(unittest.TestCase):
    """Claude 요청 변환·완료 상태·JSON 형식과 실제 SDK 직렬화를 확인한다."""

    def setUp(self) -> None:
        """독립적인 가짜 설정과 Claude SDK 응답을 준비한다."""
        self.key = SecretStr("offline-claude-key")
        self.config = Settings(
            _env_file=None,
            anthropic_api_base_url="https://claude.invalid",
            llm_timeout=15,
        )
        self.selection = AnthropicSelection(model="offline-test-model", api_key=self.key, effort="low")
        self.request = LLMRequest(
            messages=[
                LLMMessage(role="system", content="Use the manual."),
                LLMMessage(role="system", content="Answer in Korean."),
                LLMMessage(role="user", content="How is the port configured?"),
                LLMMessage(role="assistant", content="Which equipment?"),
                LLMMessage(role="user", content="The test controller."),
            ],
            max_output_tokens=256,
        )
        self.client = MagicMock()
        self.client.__enter__.return_value = self.client
        self.client.messages.create.return_value = SimpleNamespace(
            stop_reason="end_turn",
            content=[
                SimpleNamespace(type="text", text="Manual "),
                SimpleNamespace(type="thinking", thinking="Private reasoning"),
                SimpleNamespace(type="text", text="answer"),
            ],
            usage=SimpleNamespace(input_tokens=42, output_tokens=12),
        )
        self.client.messages.count_tokens.return_value = SimpleNamespace(input_tokens=42)

    def test_system_messages_and_conversation_are_preserved(self) -> None:
        """시스템 지시를 분리하고 대화 순서와 생성·계산의 입력 일치를 확인한다."""
        with (
            patch("anthropic.Anthropic", return_value=self.client) as sdk,
        ):
            result = generate_anthropic_text(self.request, self.selection, config=self.config)
            tokens = count_anthropic_input_tokens(self.request, self.selection, config=self.config)
        generated = dict(self.client.messages.create.call_args.kwargs)
        self.assertEqual(generated.pop("max_tokens"), 256)
        self.assertEqual(generated, self.client.messages.count_tokens.call_args.kwargs)
        self.assertEqual(generated["model"], "offline-test-model")
        self.assertEqual(generated["output_config"], {"effort": "low"})
        self.assertEqual(generated["messages"], [
            message.model_dump() for message in self.request.messages if message.role != "system"
        ])
        system = generated["system"]
        self.assertEqual(system, "Use the manual.\n\nAnswer in Korean.")
        self.assertEqual(result.text, "Manual answer")
        self.assertEqual((result.input_tokens, result.output_tokens, tokens), (42, 12, 42))
        self.assertEqual(sdk.call_count, 2)
        sdk.assert_called_with(
            api_key=self.key.get_secret_value(),
            base_url=str(self.config.anthropic_api_base_url),
            timeout=15,
            max_retries=0,
        )
        self.assertEqual(self.client.__exit__.call_count, 2)

    def test_user_only_request_does_not_invent_a_system_prompt(self) -> None:
        """시스템 지시가 없는 일반 대화에는 빈 시스템 필드를 보내지 않는다."""
        request = LLMRequest(messages=[LLMMessage(role="user", content="Hello")])
        with (
            patch("anthropic.Anthropic", return_value=self.client),
        ):
            count_anthropic_input_tokens(request, self.selection, config=self.config)
        self.assertNotIn("system", self.client.messages.count_tokens.call_args.kwargs)

    def test_json_instructions_are_included_in_both_operations(self) -> None:
        """JSON 지시도 입력 토큰에 포함하고 임의 필드를 가진 JSON 객체를 반환한다."""
        request = self.request.model_copy(update={"response_format": "json"})
        text = '{"custom_field": {"value": [1, true, null]}}'
        self.client.messages.create.return_value.content = [SimpleNamespace(type="text", text=text)]
        with (
            patch("anthropic.Anthropic", return_value=self.client),
        ):
            count_anthropic_input_tokens(self.request, self.selection, config=self.config)
            text_payload = dict(self.client.messages.count_tokens.call_args.kwargs)
            result = generate_anthropic_text(request, self.selection, config=self.config)
            count_anthropic_input_tokens(request, self.selection, config=self.config)
        generated = dict(self.client.messages.create.call_args.kwargs)
        generated.pop("max_tokens")
        self.assertEqual(generated, self.client.messages.count_tokens.call_args.kwargs)
        self.assertNotEqual(generated["system"], text_payload["system"])
        self.assertEqual(result.text, text)

    def test_invalid_json_is_rejected_without_exposing_the_response(self) -> None:
        """JSON 객체 이외의 답변을 수정하거나 정상 응답으로 처리하지 않는다."""
        request = self.request.model_copy(update={"response_format": "json"})
        for text in (
            "[]", "null", '"string"', "42", "```json\n{}\n```",
            '{"value":NaN}', '{"nested":{"value":Infinity}}', '{"nested":[-Infinity]}',
            "private-" + self.key.get_secret_value(),
        ):
            with (
                self.subTest(text=text),
                patch("anthropic.Anthropic", return_value=self.client),
            ):
                self.client.messages.create.return_value.content = [SimpleNamespace(type="text", text=text)]
                with self.assertRaises(LLMServiceError) as raised:
                    generate_anthropic_text(request, self.selection, config=self.config)
                self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
                self.assertTrue(raised.exception.__suppress_context__)

    def test_incomplete_or_invalid_generation_is_rejected(self) -> None:
        """토큰 잘림·거부·도구 요청과 빈 텍스트·음수 사용량을 실패로 전달한다."""
        response = self.client.messages.create.return_value
        for reason in ("max_tokens", "refusal", "tool_use", "pause_turn", "stop_sequence", None):
            with (
                self.subTest(reason=reason),
                patch("anthropic.Anthropic", return_value=self.client),
            ):
                response.stop_reason = reason
                with self.assertRaises(LLMServiceError):
                    generate_anthropic_text(self.request, self.selection, config=self.config)
        response.stop_reason = "end_turn"
        for content, usage in (
            ([], SimpleNamespace(input_tokens=42, output_tokens=12)),
            ([SimpleNamespace(type="text", text="   ")], SimpleNamespace(input_tokens=42, output_tokens=12)),
            (
                [SimpleNamespace(type="thinking", thinking="Private")],
                SimpleNamespace(input_tokens=42, output_tokens=12),
            ),
            (
                [SimpleNamespace(type="text", text="Answer")],
                SimpleNamespace(input_tokens=-1, output_tokens=12),
            ),
        ):
            with (
                self.subTest(content=content, usage=usage),
                patch("anthropic.Anthropic", return_value=self.client),
            ):
                response.content, response.usage = content, usage
                with self.assertRaises(LLMServiceError):
                    generate_anthropic_text(self.request, self.selection, config=self.config)

    def test_missing_key_never_uses_ambient_anthropic_credentials(self) -> None:
        """명시적인 키가 없으면 Anthropic 환경변수로 대신 인증하지 않는다."""
        with (
            patch.dict(os.environ, {"ANTHROPIC_API_KEY": "ambient-key-must-not-be-used"}),
            patch("anthropic.Anthropic") as sdk,
        ):
            for operation in (generate_anthropic_text, count_anthropic_input_tokens):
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

    def test_sdk_errors_are_safe_and_close_the_client(self) -> None:
        """SDK 오류의 원문과 키를 숨기면서 클라이언트를 종료한다."""
        for operation, endpoint in (
            (generate_anthropic_text, self.client.messages.create),
            (count_anthropic_input_tokens, self.client.messages.count_tokens),
        ):
            with (
                self.subTest(operation=operation.__name__),
                patch("anthropic.Anthropic", return_value=self.client),
            ):
                endpoint.side_effect = AnthropicError("Private response: " + self.key.get_secret_value())
                with self.assertRaises(LLMServiceError) as raised:
                    operation(self.request, self.selection, config=self.config)
                self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
                self.assertIsNone(raised.exception.__cause__)
                self.assertTrue(raised.exception.__suppress_context__)
        self.assertEqual(self.client.__exit__.call_count, 2)

    def test_token_count_distinguishes_timeout_and_connection_failure(self) -> None:
        """토큰 계산의 시간 초과와 연결 장애를 구분하고 요청의 비밀값은 숨긴다."""
        private_text = "private-network-detail-" + self.key.get_secret_value()
        request = httpx2.Request(
            "POST", "https://claude.invalid/v1/messages/count_tokens",
            headers={"Authorization": "Bearer " + self.key.get_secret_value()},
        )
        for error, expected in (
            (
                APITimeoutError(request=request),
                f"Claude 입력 토큰 계산 요청이 제한 시간({self.config.llm_timeout:g}초)을 초과했습니다.",
            ),
            (
                APIConnectionError(message=private_text, request=request),
                "Claude 입력 토큰 계산 API에 연결하지 못했습니다. 네트워크·프록시·TLS 설정을 확인해 주세요.",
            ),
        ):
            with (
                self.subTest(error=type(error).__name__),
                patch("anthropic.Anthropic", return_value=self.client),
                self.assertRaises(LLMServiceError) as raised,
            ):
                self.client.messages.count_tokens.side_effect = error
                count_anthropic_input_tokens(self.request, self.selection, config=self.config)
            self.assertEqual(str(raised.exception), expected)
            self.assertNotIn(private_text, str(raised.exception))
            self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
            self.assertTrue(raised.exception.__suppress_context__)
        self.assertEqual(self.client.__exit__.call_count, 2)

    def test_token_count_http_errors_explain_the_action_without_exposing_response(self) -> None:
        """토큰 계산 HTTP 오류는 상태와 대응 사유를 알리고 제공자의 응답 원문은 숨긴다."""
        private_text = "private-provider-response-" + self.key.get_secret_value()
        request = httpx2.Request("POST", "https://claude.invalid/v1/messages/count_tokens")
        for status, expected in (
            (400, "요청"), (401, "API 키"), (403, "권한"), (404, "모델"),
            (413, "입력"), (429, "한도"), (500, "내부 오류"), (529, "과부하"),
            (418, "실패"),
        ):
            with (
                self.subTest(status=status),
                patch("anthropic.Anthropic", return_value=self.client),
                self.assertRaises(LLMServiceError) as raised,
            ):
                body = {"error": {"type": "test_api_error", "message": private_text}}
                response = httpx2.Response(status, request=request, json=body)
                self.client.messages.count_tokens.side_effect = APIStatusError(
                    private_text, response=response, body=body,
                )
                count_anthropic_input_tokens(self.request, self.selection, config=self.config)
            self.assertIn(f"HTTP {status}", str(raised.exception))
            self.assertIn(expected, str(raised.exception))
            self.assertNotIn(private_text, str(raised.exception))
            self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
            self.assertIsNone(raised.exception.__cause__)
            self.assertTrue(raised.exception.__suppress_context__)
        self.assertEqual(self.client.__exit__.call_count, 9)

    def test_token_count_identifies_account_limits_in_bad_requests(self) -> None:
        """HTTP 400의 계정 크레딧·사용 한도 오류를 일반적인 입력 오류와 구분한다."""
        request = httpx2.Request("POST", "https://claude.invalid/v1/messages/count_tokens")
        for detail in ("credit balance", "spend limit", "usage limit", "CREDIT LIMIT"):
            private_text = detail + " private-account-detail-" + self.key.get_secret_value()
            body = {"error": {"type": "invalid_request_error", "message": private_text}}
            with (
                self.subTest(detail=detail),
                patch("anthropic.Anthropic", return_value=self.client),
                self.assertRaises(LLMServiceError) as raised,
            ):
                self.client.messages.count_tokens.side_effect = APIStatusError(
                    private_text, response=httpx2.Response(400, request=request, json=body), body=body,
                )
                count_anthropic_input_tokens(self.request, self.selection, config=self.config)
            self.assertIn("HTTP 400", str(raised.exception))
            self.assertIn("Claude API 계정의 크레딧 또는 사용 한도를 확인해 주세요.", str(raised.exception))
            self.assertNotIn(private_text, str(raised.exception))
            self.assertNotIn(self.key.get_secret_value(), str(raised.exception))
            self.assertTrue(raised.exception.__suppress_context__)
        self.assertEqual(self.client.__exit__.call_count, 4)

    def test_provider_serializes_native_api_requests(self) -> None:
        """실제 SDK가 선택한 옵션의 네이티브 경로·인증·본문을 만드는지 확인한다."""
        requests: list[httpx2.Request] = []

        def respond(request: httpx2.Request) -> httpx2.Response:
            """실제 통신 대신 요청을 기록하고 Claude 형식의 JSON 응답을 보낸다."""
            requests.append(request)
            body = {"input_tokens": 42}
            if request.url.path == "/v1/messages":
                body = {
                    "id": "msg_test", "type": "message", "role": "assistant",
                    "model": "offline-test-model", "stop_reason": "end_turn", "stop_sequence": None,
                    "content": [{"type": "text", "text": '{"answer":"SDK response"}'}],
                    "usage": {"input_tokens": 42, "output_tokens": 12},
                }
            return httpx2.Response(200, json=body)

        def make_client(**kwargs: object) -> Anthropic:
            """브릿지가 지정한 설정에 모의 전송 계층만 추가하여 SDK를 초기화한다."""
            return Anthropic(**kwargs, http_client=httpx2.Client(transport=httpx2.MockTransport(respond)))

        request = self.request.model_copy(update={"response_format": "json"})
        with (
            patch("anthropic.Anthropic", side_effect=make_client),
        ):
            result = generate_anthropic_text(request, self.selection, config=self.config)
            tokens = count_anthropic_input_tokens(request, self.selection, config=self.config)
        self.assertEqual([item.url.path for item in requests], ["/v1/messages", "/v1/messages/count_tokens"])
        for item in requests:
            self.assertEqual(item.method, "POST")
            self.assertEqual(item.url.host, "claude.invalid")
            self.assertEqual(item.headers["Authorization"], "Bearer " + self.key.get_secret_value())
            self.assertIn("anthropic-version", item.headers)
            self.assertNotIn(self.key.get_secret_value(), item.content.decode())
        generation_body, count_body = (json.loads(item.content) for item in requests)
        self.assertEqual(generation_body.pop("max_tokens"), 256)
        self.assertEqual(generation_body, count_body)
        self.assertEqual(json.loads(result.text), {"answer": "SDK response"})
        self.assertEqual((tokens, result.input_tokens, result.output_tokens), (42, 42, 12))

    def test_automatic_effort_uses_the_model_default(self) -> None:
        """자동 추론 수준은 생성과 토큰 계산에서 생략해 모델 기본값을 사용한다."""
        selection = self.selection.model_copy(update={"effort": None})
        with patch("anthropic.Anthropic", return_value=self.client):
            generate_anthropic_text(self.request, selection, config=self.config)
            count_anthropic_input_tokens(self.request, selection, config=self.config)
        self.assertNotIn("output_config", self.client.messages.create.call_args.kwargs)
        self.assertNotIn("output_config", self.client.messages.count_tokens.call_args.kwargs)

    def test_model_list_uses_each_models_supported_efforts(self) -> None:
        """Sonnet을 우선하고 모델별 지원 여부가 확인된 추론 수준만 반환한다."""
        capabilities = SimpleNamespace(effort=EffortCapability(
            supported=True, low={"supported": True}, medium={"supported": True},
            high={"supported": True}, max={"supported": False}, xhigh=None,
        ))
        self.client.models.list.return_value = [
            SimpleNamespace(id="opus-test", display_name="Opus Test", line="opus", capabilities=capabilities),
            SimpleNamespace(id="sonnet-test", display_name="Sonnet Test", line="sonnet", capabilities=capabilities),
            SimpleNamespace(id="legacy-test", display_name="Legacy Test", line=None, capabilities=None),
        ]
        with patch("anthropic.Anthropic", return_value=self.client) as sdk:
            models = list_anthropic_models(self.key, config=self.config)
        self.assertEqual([model.id for model in models], ["sonnet-test", "opus-test", "legacy-test"])
        self.assertEqual(models[0].efforts, ["low", "medium", "high"])
        self.assertEqual(models[2].efforts, [])
        self.client.models.list.assert_called_once_with(lifecycle=["active"])
        sdk.assert_called_once_with(
            api_key=self.key.get_secret_value(), base_url=str(self.config.anthropic_api_base_url),
            timeout=15, max_retries=0,
        )
        self.client.__exit__.assert_called_once()

    def test_unavailable_model_list_is_an_explicit_error(self) -> None:
        """빈 모델 목록이나 API 오류를 정상 선택지로 숨기지 않는다."""
        with patch("anthropic.Anthropic", return_value=self.client):
            self.client.models.list.return_value = []
            with self.assertRaises(LLMServiceError):
                list_anthropic_models(self.key, config=self.config)
            self.client.models.list.side_effect = AnthropicError(self.key.get_secret_value())
            with self.assertRaises(LLMServiceError) as raised:
                list_anthropic_models(self.key, config=self.config)
        self.assertNotIn(self.key.get_secret_value(), str(raised.exception))

    def test_model_lookup_requires_an_explicit_key(self) -> None:
        """모델 조회도 SDK의 외부 인증으로 자동 대체하지 않는다."""
        with patch("anthropic.Anthropic") as sdk:
            for key in (None, SecretStr(""), SecretStr("   ")):
                with self.subTest(key=repr(key)), self.assertRaises(LLMConfigurationError):
                    list_anthropic_models(key, config=self.config)
        sdk.assert_not_called()


if __name__ == "__main__":
    unittest.main()
