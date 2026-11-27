"""질문 본문을 바꾸지 않고 HTTP 쿠키로 대화 세션을 연결하는지 검증한다."""

import os
import unittest
from uuid import UUID, uuid4
from unittest.mock import patch

from fastapi.testclient import TestClient

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-conversation-key"}),
):
    from app.core.config import Settings, settings
    from app.main import app
    from app.schemas import AnthropicSelection, QuestionRequest, QuestionResponse
    from app.services import ConversationServiceError


class ConversationHTTPTests(unittest.TestCase):
    """클라이언트별 세션 격리와 쿠키 보안 속성·실패 응답을 확인한다."""

    def setUp(self) -> None:
        """외부 저장소와 AI를 격리한 질문 서비스를 준비한다."""
        self.endpoint = settings.api_prefix + "/questions"
        self.selection = AnthropicSelection(model="offline-conversation-model", api_key="offline-ui-key", effort="low")
        self.resolve = self.enterContext(patch(
            "app.api.routes.llm.resolve_selection", return_value=self.selection,
        ))
        self.service = self.enterContext(patch(
            "app.api.routes.conversations.answer_in_conversation", side_effect=self.reply,
        ))

    def reply(
        self, payload: QuestionRequest, session_id: UUID | None, *, config: Settings = settings,
    ) -> tuple[QuestionResponse, UUID]:
        """쿠키 전파만 확인할 수 있도록 요청 내용과 서버가 발급한 식별자를 반환한다."""
        return QuestionResponse(answer=payload.question, answer_mode="general", sources=[]), session_id or uuid4()

    def test_cookies_persist_per_client_without_extra_body_fields(self) -> None:
        """같은 클라이언트의 후속 질문만 기존 식별자를 전달하며 다른 클라이언트와 섞이지 않는다."""
        first = TestClient(app)
        second = TestClient(app)
        self.addCleanup(first.close)
        self.addCleanup(second.close)
        response = first.post(self.endpoint, json={"question": "R-10 설정"})
        self.assertEqual(response.status_code, 200, response.text)
        first_id = UUID(first.cookies["llmrag_session"])
        response = second.post(self.endpoint, json={"question": "R-20 설정"})
        self.assertEqual(response.status_code, 200, response.text)
        second_id = UUID(second.cookies["llmrag_session"])
        self.assertNotEqual(first_id, second_id)
        response = first.post(self.endpoint, json={"question": "그럼 초기화는?"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self.service.call_args.args[1], first_id)
        self.assertEqual(self.service.call_args.args[0].question, "그럼 초기화는?")
        self.assertIs(self.service.call_args.args[0].llm, self.selection)
        self.resolve.assert_called_with(None)

    def test_explicit_selection_is_resolved_before_conversation_processing(self) -> None:
        """UI가 보낸 제공자별 선택을 검증한 뒤 확정된 선택으로 대화 서비스를 호출한다."""
        client = TestClient(app)
        self.addCleanup(client.close)
        response = client.post(self.endpoint, json={
            "question": "설정 방법",
            "llm": {
                "provider": "anthropic", "model": "offline-conversation-model",
                "api_key": "offline-ui-key", "effort": "low",
            },
        })
        self.assertEqual(response.status_code, 200, response.text)
        requested = self.resolve.call_args.args[0]
        self.assertEqual(requested.provider, "anthropic")
        self.assertEqual(requested.effort, "low")
        self.assertEqual(requested.api_key.get_secret_value(), "offline-ui-key")
        self.assertIs(self.service.call_args.args[0].llm, self.selection)
        self.assertNotIn("offline-ui-key", response.text)

    def test_cookie_attributes_follow_request_scheme_and_configured_path(self) -> None:
        """HTTPS 쿠키에 보안 속성과 현재 API 경로·보관 시간을 지정한다."""
        client = TestClient(app, base_url="https://testserver")
        self.addCleanup(client.close)
        response = client.post(self.endpoint, json={"question": "설정 방법"})
        cookie = response.headers["set-cookie"].casefold()
        self.assertIn("httponly", cookie)
        self.assertIn("secure", cookie)
        self.assertIn("samesite=lax", cookie)
        self.assertIn("path=" + self.endpoint.casefold(), cookie)
        self.assertIn("max-age=" + str(settings.conversation_ttl_seconds), cookie)

    def test_invalid_session_cookie_is_rejected_by_request_validation(self) -> None:
        """잘못된 식별자는 공통 요청 검증에서 거부하고 저장 서비스에 전달하지 않는다."""
        client = TestClient(app)
        self.addCleanup(client.close)
        client.cookies.set("llmrag_session", "not-a-uuid")
        response = client.post(self.endpoint, json={"question": "설정 방법"})
        self.assertEqual(response.status_code, 422)
        self.service.assert_not_called()

    def test_storage_failure_does_not_issue_a_success_session_cookie(self) -> None:
        """대화 저장 실패를 명시적인 오류로 전달하고 성공한 세션처럼 쿠키를 발급하지 않는다."""
        self.service.side_effect = ConversationServiceError("대화 저장 테스트 오류")
        client = TestClient(app)
        self.addCleanup(client.close)
        response = client.post(self.endpoint, json={"question": "설정 방법"})
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("set-cookie", response.headers)


if __name__ == "__main__":
    unittest.main()
