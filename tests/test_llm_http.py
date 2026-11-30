"""모의 제공자로 모델 선택 API와 비밀값 없는 오류 응답을 검증한다."""

import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "sk-offline-http-key"}),
):
    from app.core.config import settings
    from app.main import app
    from app.schemas import AnthropicModelOption, OpenAIModelOption, QuestionResponse
    from app.services import LLMServiceError, llm


class LLMHTTPTests(unittest.TestCase):
    """모델 조회·옵션 검증·질문별 인증과 오류 응답의 키 비노출을 확인한다."""

    def setUp(self) -> None:
        """실제 네트워크와 대화 저장을 모의 처리한 API 클라이언트를 준비한다."""
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.endpoint = settings.api_prefix
        self.key = "sk-ant-private-http-key"
        self.models = self.enterContext(patch.object(llm, "list_anthropic_models", return_value=[
            AnthropicModelOption(id="offline-claude", label="Offline Claude", efforts=["low", "high"]),
        ]))
        self.openai_models = self.enterContext(patch.object(llm, "list_openai_models", return_value=[
            OpenAIModelOption(id="offline-openai", label="Offline OpenAI", reasoning_efforts=["low"]),
        ]))
        self.answer = self.enterContext(patch(
            "app.api.routes.conversations.answer_in_conversation",
            return_value=(QuestionResponse(answer="Offline answer", answer_mode="general", sources=[]), uuid4()),
        ))
        self.selection = {"provider": "anthropic", "model": "offline-claude", "api_key": self.key, "effort": "low"}

    def test_model_lookup_returns_only_public_choices(self) -> None:
        """키를 제공자 조회에만 쓰고 모델 응답에 인증 정보를 포함하지 않는다."""
        response = self.client.post(self.endpoint + "/llm/models", json={
            "provider": "anthropic", "api_key": self.key,
        })
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["models"][0]["efforts"], ["low", "high"])
        self.assertNotIn(self.key, response.text)
        self.assertEqual(self.models.call_args.args[0].get_secret_value(), self.key)

    def test_question_passes_a_validated_selection_without_returning_the_key(self) -> None:
        """질문 서비스가 검증된 제공자·모델·키·전용 옵션을 받고 응답은 기존 계약을 유지한다."""
        response = self.client.post(self.endpoint + "/questions", json={"question": "Explain", "llm": self.selection})
        self.assertEqual(response.status_code, 200, response.text)
        sent = self.answer.call_args.args[0]
        self.assertEqual((sent.llm.provider, sent.llm.model, sent.llm.effort), ("anthropic", "offline-claude", "low"))
        self.assertEqual(sent.llm.api_key.get_secret_value(), self.key)
        self.assertEqual(set(response.json()), {"answer", "answer_mode", "sources", "session_id"})
        self.assertNotIn(self.key, response.text)

    def test_unavailable_model_or_option_is_rejected_before_answering(self) -> None:
        """조회한 모델에서 허용되지 않는 선택은 422로 알리고 답변 생성을 실행하지 않는다."""
        for update in ({"model": "unknown-model"}, {"effort": "max"}):
            with self.subTest(update=update):
                response = self.client.post(self.endpoint + "/questions", json={
                    "question": "Explain", "llm": {**self.selection, **update},
                })
                self.assertEqual(response.status_code, 422, response.text)
                self.assertEqual(response.json()["detail"]["code"], "invalid_llm_selection")
                self.assertNotIn(self.key, response.text)
        self.answer.assert_not_called()

    def test_validation_errors_never_echo_secret_body_or_provider_tag(self) -> None:
        """중첩·최상위·태그 검증 오류에도 요청 키가 응답 원문으로 되돌아가지 않는다."""
        for body in (
            {"question": "Explain", "llm": {**self.selection, "effort": "unsupported"}},
            {"question": "Explain", "llm": {**self.selection, "reasoning_effort": "low"}},
            {"question": "Explain", "llm": {**self.selection, "provider": self.key}},
            {"question": "Explain", "llm": self.selection, "unexpected": self.key},
        ):
            with self.subTest(body_fields=list(body)):
                response = self.client.post(self.endpoint + "/questions", json=body)
                self.assertEqual(response.status_code, 422, response.text)
                self.assertNotIn(self.key, response.text)
        self.answer.assert_not_called()

    def test_model_lookup_failure_is_an_explicit_gateway_error(self) -> None:
        """모델 조회 실패를 빈 목록이나 연결 성공 응답으로 처리하지 않는다."""
        self.models.side_effect = LLMServiceError("모델 목록 조회 테스트 오류")
        response = self.client.post(self.endpoint + "/llm/models", json={
            "provider": "anthropic", "api_key": self.key,
        })
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json()["detail"]["message"], "모델 목록 조회 테스트 오류")
        self.assertNotIn(self.key, response.text)

    def test_different_requests_keep_their_own_provider_and_credentials(self) -> None:
        """연속 요청이 전역 제공자나 키를 변경하지 않고 각각의 선택을 전달한다."""
        selections = [self.selection, {"provider": "openai", "model": "offline-openai", "api_key": "sk-other-request"}]
        for selection in selections:
            response = self.client.post(self.endpoint + "/questions", json={"question": "Explain", "llm": selection})
            self.assertEqual(response.status_code, 200, response.text)
        sent = [call.args[0].llm for call in self.answer.call_args_list]
        self.assertEqual([item.provider for item in sent], ["anthropic", "openai"])
        self.assertEqual([item.api_key.get_secret_value() for item in sent], [self.key, "sk-other-request"])


if __name__ == "__main__":
    unittest.main()
