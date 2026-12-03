"""질문 본문을 바꾸지 않고 HTTP 쿠키로 대화 세션을 연결하는지 검증한다."""

import os
import unittest
from datetime import datetime, timezone
from unittest.mock import patch
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-conversation-key"}),
):
    from app.core.config import Settings, settings
    from app.main import app
    from app.schemas import (
        AnthropicSelection,
        ConversationDetailResponse,
        ConversationSummary,
        ConversationTurn,
        QuestionRequest,
        QuestionResponse,
    )
    from app.services import ConversationNotFoundError, ConversationServiceError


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
        resolved = session_id or uuid4()
        return (
            QuestionResponse(answer=payload.question, answer_mode="general", sources=[], session_id=resolved),
            resolved,
        )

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

    def test_body_session_id_overrides_cookie_and_is_echoed_back(self) -> None:
        """본문 세션 식별자가 쿠키보다 우선하며 응답과 갱신된 쿠키에 동일하게 반영된다."""
        client = TestClient(app)
        self.addCleanup(client.close)
        client.cookies.set("llmrag_session", str(UUID(int=501)))
        requested = UUID(int=502)
        response = client.post(self.endpoint, json={
            "question": "이어서 알려줘", "session_id": str(requested),
        })
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self.service.call_args.args[1], requested)
        self.assertEqual(UUID(response.json()["session_id"]), requested)
        self.assertIn(f"llmrag_session={requested}", response.headers["set-cookie"])


class ConversationStoreHTTPTests(unittest.TestCase):
    """세션 목록·조회·삭제 엔드포인트가 저장 서비스의 계약을 그대로 노출하는지 확인한다."""

    def setUp(self) -> None:
        """세션 관리 서비스를 격리한 클라이언트를 준비한다."""
        self.base = settings.api_prefix
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_list_endpoint_returns_stored_summaries(self) -> None:
        """목록 엔드포인트가 저장 서비스가 만든 요약을 응답 본문으로 반환한다."""
        summary = ConversationSummary(
            session_id=UUID(int=601), title="첫 질문", turn_count=2,
            updated_at=datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
        )
        with patch("app.api.routes.conversations.list_conversations", return_value=[summary]):
            response = self.client.get(self.base + "/conversations")
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()["conversations"]
        self.assertEqual(len(body), 1)
        self.assertEqual(body[0]["session_id"], str(summary.session_id))
        self.assertEqual(body[0]["title"], "첫 질문")
        self.assertEqual(body[0]["turn_count"], 2)
        self.assertEqual(body[0]["updated_at"], "2026-01-02T03:04:05Z")

    def test_detail_endpoint_returns_stored_turns(self) -> None:
        """조회 엔드포인트가 요청한 식별자의 이력을 반환한다."""
        detail = ConversationDetailResponse(
            session_id=UUID(int=601), title="첫 질문",
            turns=[ConversationTurn(question="첫 질문", resolved_question="첫 질문", answer="첫 답변")],
        )
        with patch("app.api.routes.conversations.read_conversation", return_value=detail) as read:
            response = self.client.get(f"{self.base}/conversations/{detail.session_id}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["title"], "첫 질문")
        self.assertEqual(response.json()["turns"][0]["answer"], "첫 답변")
        self.assertEqual(read.call_args.args[0], detail.session_id)

    def test_missing_conversation_is_reported_as_not_found(self) -> None:
        """없는 세션 조회·삭제를 404와 공통 오류 코드로 알린다."""
        error = ConversationNotFoundError("요청한 대화 세션이 없거나 보관 기간이 지났습니다.")
        with patch("app.api.routes.conversations.read_conversation", side_effect=error):
            response = self.client.get(f"{self.base}/conversations/{UUID(int=601)}")
        self.assertEqual(response.status_code, 404, response.text)
        self.assertEqual(response.json()["detail"]["code"], "conversation_not_found")
        with patch("app.api.routes.conversations.delete_conversation", side_effect=error):
            response = self.client.delete(f"{self.base}/conversations/{UUID(int=601)}")
        self.assertEqual(response.status_code, 404, response.text)
        self.assertEqual(response.json()["detail"]["code"], "conversation_not_found")

    def test_delete_endpoint_removes_the_session_and_returns_204(self) -> None:
        """삭제 엔드포인트가 식별자를 전달하고 내용 없는 성공을 반환한다."""
        with patch("app.api.routes.conversations.delete_conversation", return_value=None) as delete:
            response = self.client.delete(f"{self.base}/conversations/{UUID(int=601)}")
        self.assertEqual(response.status_code, 204, response.text)
        self.assertEqual(response.content, b"")
        self.assertEqual(delete.call_args.args[0], UUID(int=601))

    def test_create_endpoint_issues_a_fresh_session_identifier(self) -> None:
        """생성 엔드포인트가 저장 서비스가 발급한 식별자를 201로 반환한다."""
        created = UUID(int=602)
        with patch("app.api.routes.conversations.create_conversation", return_value=created) as create:
            response = self.client.post(self.base + "/conversations")
        self.assertEqual(response.status_code, 201, response.text)
        self.assertEqual(UUID(response.json()["session_id"]), created)
        create.assert_called_once()


if __name__ == "__main__":
    unittest.main()
