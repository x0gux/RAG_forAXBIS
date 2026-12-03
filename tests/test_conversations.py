"""실제 DB나 AI 호출 없이 대화 세션의 격리·문맥·저장 실패 처리를 검증한다."""

import json
import os
import unittest
from datetime import datetime, timezone
from typing import Any
from unittest.mock import MagicMock, patch
from uuid import UUID

import psycopg

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {
        "DATABASE_PASSWORD": "offline-conversation-database-key",
        "POSTGRES_ADMIN_PASSWORD": "offline-conversation-admin-key",
        "QDRANT_API_KEY": "offline-conversation-vector-key",
        "LLM_API_KEY": "offline-conversation-llm-key",
    }),
):
    from app.core.config import Settings
    from app.schemas import (
        AnthropicSelection,
        ConversationTurn,
        LLMResponse,
        ManualMetadata,
        QuestionRequest,
        QuestionResponse,
        Source,
    )
    from app.services import (
        ConversationNotFoundError,
        ConversationServiceError,
        LLMServiceError,
        RAGInputTooLargeError,
        SearchServiceError,
        conversations,
    )


class ConversationServiceTests(unittest.TestCase):
    """세션별 이전 대화와 원질문을 보존하고 정상 처리한 대화만 저장하는지 확인한다."""

    def setUp(self) -> None:
        """가짜 DB 트랜잭션·대화 이력·AI와 검색 응답을 준비한다."""
        self.config = Settings(
            _env_file=None, database_password="offline-conversation-database-key",
            conversation_max_turns=6, conversation_ttl_seconds=86400,
            conversation_rewrite_max_tokens=256, rag_max_input_tokens=1000,
        )
        self.session_id = UUID(int=301)
        self.request = QuestionRequest(question="그럼 초기화는 어떻게 하나요?")
        self.previous = ConversationTurn(
            question="R-10 통신 설정을 알려줘.", resolved_question="R-10 통신 설정을 알려줘.",
            answer="R-10의 통신 설정을 확인하세요.",
            source_metadata=[ManualMetadata(robot_models=["R-10"])],
        )
        self.reply = QuestionResponse(answer="오프라인 답변", answer_mode="general", sources=[])
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connection.execute.return_value.fetchone.return_value = None
        self.connect = self.enterContext(
            patch.object(conversations.psycopg, "connect", return_value=self.connection),
        )
        self.count = self.enterContext(
            patch.object(conversations, "count_input_tokens", return_value=100),
        )
        self.generate = self.enterContext(
            patch.object(conversations, "generate_text", return_value=LLMResponse(
                text=json.dumps({"question": "R-10 초기화 방법을 알려줘."}),
            )),
        )
        self.answer = self.enterContext(
            patch.object(conversations.rag, "answer_question", return_value=self.reply),
        )

    def stored_turns(self) -> list[dict[str, Any]]:
        """정상 저장 UPDATE에 전달한 대화 목록을 읽는다."""
        updates = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("UPDATE")
        ]
        self.assertEqual(len(updates), 1)
        return updates[0].args[1][0].obj

    def test_first_question_creates_server_session_without_rewrite(self) -> None:
        """처음 보낸 질문을 그대로 처리하고 서버가 생성한 세션에 저장한다."""
        result, session_id = conversations.answer_in_conversation(self.request, None, config=self.config)
        self.assertEqual(result.answer, self.reply.answer)
        self.assertEqual(result.session_id, session_id)
        self.assertIsInstance(session_id, UUID)
        self.answer.assert_called_once_with(self.request, config=self.config)
        self.generate.assert_not_called()
        self.count.assert_not_called()
        self.assertEqual(self.stored_turns(), [{
            "question": self.request.question, "resolved_question": self.request.question,
            "answer": self.reply.answer, "source_metadata": [],
        }])
        updates = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("UPDATE")
        ]
        expires_at, written_session = updates[0].args[1][1:]
        self.assertIsInstance(expires_at, datetime)
        self.assertIsNotNone(expires_at.tzinfo)
        self.assertEqual(written_session, session_id)
        self.assertEqual(self.connection.__exit__.call_args.args, (None, None, None))

    def test_followup_uses_locked_history_and_preserves_original_question(self) -> None:
        """이전 장비 정보로 질문을 보완하되 원질문과 보완문을 따로 저장한다."""
        self.connection.execute.return_value.fetchone.return_value = ([self.previous.model_dump()],)
        result, session_id = conversations.answer_in_conversation(
            self.request, self.session_id, config=self.config,
        )
        self.assertEqual((result.answer, result.session_id, session_id), (self.reply.answer, self.session_id, self.session_id))
        sent = self.generate.call_args.args[0]
        self.assertEqual(sent.response_format, "json")
        self.assertEqual(sent.max_output_tokens, 256)
        self.assertEqual(json.loads(sent.messages[-1].content), {
            "history": [self.previous.model_dump()], "question": self.request.question,
        })
        self.assertEqual(self.answer.call_args.args[0].question, "R-10 초기화 방법을 알려줘.")
        self.assertEqual(self.stored_turns()[-1]["question"], self.request.question)
        self.assertEqual(self.stored_turns()[-1]["resolved_question"], "R-10 초기화 방법을 알려줘.")
        reads = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("SELECT")
        ]
        self.assertEqual(len(reads), 1)
        self.assertIn("FOR UPDATE", reads[0].args[0].upper())
        self.assertEqual(reads[0].args[1][0], self.session_id)

    def test_new_explicit_model_remains_the_current_question(self) -> None:
        """새 모델을 명시한 질문을 이전 모델의 질문으로 덮어쓰지 않고 AI에 전달한다."""
        self.connection.execute.return_value.fetchone.return_value = ([self.previous.model_dump()],)
        request = QuestionRequest(question="R-20의 E123 오류는 무엇인가요?")
        self.generate.return_value = LLMResponse(text=json.dumps({"question": request.question}))
        conversations.answer_in_conversation(request, self.session_id, config=self.config)
        sent = json.loads(self.generate.call_args.args[0].messages[-1].content)
        self.assertEqual(sent["question"], request.question)
        self.assertEqual(self.answer.call_args.args[0], request)
        self.assertEqual(self.stored_turns()[-1]["question"], request.question)

    def test_ui_selection_survives_rewrite_without_storing_credentials(self) -> None:
        """UI 선택을 보완용 토큰 계산·생성·검색 답변에 유지하고 키는 이력과 지시문에 저장하지 않는다."""
        self.connection.execute.return_value.fetchone.return_value = ([self.previous.model_dump()],)
        selection = AnthropicSelection(
            model="offline-ui-claude", api_key="offline-ui-private-key", effort="high",
        )
        request = QuestionRequest(question=self.request.question, llm=selection)
        conversations.answer_in_conversation(request, self.session_id, config=self.config)
        self.assertIs(self.count.call_args.kwargs["selection"], selection)
        self.assertIs(self.generate.call_args.kwargs["selection"], selection)
        resolved = self.answer.call_args.args[0]
        self.assertEqual(resolved.question, "R-10 초기화 방법을 알려줘.")
        self.assertIs(resolved.llm, selection)
        messages = [message.content for message in self.generate.call_args.args[0].messages]
        self.assertNotIn("offline-ui-private-key", json.dumps(messages))
        stored = self.stored_turns()
        self.assertNotIn("offline-ui-private-key", json.dumps(stored))
        self.assertEqual(set(stored[-1]), {"question", "resolved_question", "answer", "source_metadata"})

    def test_different_sessions_do_not_share_history(self) -> None:
        """각 세션 ID로 조회한 이력만 해당 질문 보완에 전달한다."""
        other_session = UUID(int=302)
        other_turn = ConversationTurn(
            question="Private R-20 question", resolved_question="Private R-20 question",
            answer="Private R-20 answer",
        )
        self.connection.execute.return_value.fetchone.side_effect = [
            ([self.previous.model_dump()],), ([other_turn.model_dump()],),
        ]
        conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
        conversations.answer_in_conversation(self.request, other_session, config=self.config)
        prompts = [json.loads(call.args[0].messages[-1].content) for call in self.generate.call_args_list]
        self.assertEqual(prompts[0]["history"], [self.previous.model_dump()])
        self.assertEqual(prompts[1]["history"], [other_turn.model_dump()])
        self.assertNotIn("Private R-20", json.dumps(prompts[0]))
        reads = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("SELECT")
        ]
        self.assertEqual([call.args[1][0] for call in reads], [self.session_id, other_session])

    def test_unknown_or_expired_session_rotates_instead_of_reusing_supplied_id(self) -> None:
        """유효한 저장 이력이 없는 쿠키는 새 서버 UUID로 교체한다."""
        result, session_id = conversations.answer_in_conversation(
            self.request, self.session_id, config=self.config,
        )
        self.assertEqual(result.session_id, session_id)
        self.assertNotEqual(session_id, self.session_id)
        self.generate.assert_not_called()
        inserts = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("INSERT")
        ]
        self.assertEqual(len(inserts), 1)
        self.assertEqual(inserts[0].args[1][0], session_id)
        self.assertEqual(inserts[0].args[1][1].obj, [])
        deletes = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("DELETE")
        ]
        self.assertEqual(len(deletes), 1)
        self.assertIn("SKIP LOCKED", deletes[0].args[0].upper())

    def test_saved_history_is_bounded_and_contains_no_source_body(self) -> None:
        """보관 개수를 제한하고 출처 본문 대신 장비 메타데이터만 이력에 남긴다."""
        older = self.previous.model_copy(update={"question": "Older turn"})
        self.connection.execute.return_value.fetchone.return_value = ([
            older.model_dump(), self.previous.model_dump(),
        ],)
        metadata = ManualMetadata(robot_models=["R-10"])
        self.answer.return_value = QuestionResponse(
            answer="오프라인 매뉴얼 답변", answer_mode="manual",
            sources=[Source(
                manual_id=UUID(int=1000), chunk_id=UUID(int=1001), title="Offline manual",
                content="Private source text excluded from conversation storage", metadata=metadata,
            )],
        )
        config = self.config.model_copy(update={"conversation_max_turns": 2})
        conversations.answer_in_conversation(self.request, self.session_id, config=config)
        stored = self.stored_turns()
        self.assertEqual(len(stored), 2)
        self.assertEqual(stored[0]["question"], self.previous.question)
        self.assertEqual(stored[1]["source_metadata"], [metadata.model_dump()])
        self.assertNotIn("Private source text", json.dumps(stored))

    def test_token_limit_discards_oldest_context_first(self) -> None:
        """질문 보완 입력이 길면 오래된 대화부터 제외하고 최근 문맥을 유지한다."""
        older = self.previous.model_copy(update={"question": "Older turn"})
        self.connection.execute.return_value.fetchone.return_value = ([
            older.model_dump(), self.previous.model_dump(),
        ],)
        self.count.side_effect = [1001, 100]
        conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
        sent = json.loads(self.generate.call_args.args[0].messages[-1].content)
        self.assertEqual(sent["history"], [self.previous.model_dump()])
        self.assertEqual(sent["question"], self.request.question)

    def test_empty_trimmed_context_skips_rewrite_without_losing_current_question(self) -> None:
        """이력을 모두 제외해야 하면 원질문을 그대로 처리한다."""
        self.connection.execute.return_value.fetchone.return_value = ([self.previous.model_dump()],)
        self.count.side_effect = [1001, 100]
        conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
        self.generate.assert_not_called()
        self.answer.assert_called_once_with(self.request, config=self.config)

    def test_oversized_current_question_rolls_back_without_saving(self) -> None:
        """이력을 비워도 질문이 한도를 넘으면 생성·검색·저장을 진행하지 않는다."""
        self.connection.execute.return_value.fetchone.return_value = ([self.previous.model_dump()],)
        self.count.return_value = 1001
        with self.assertRaises(RAGInputTooLargeError):
            conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
        self.generate.assert_not_called()
        self.answer.assert_not_called()
        self.assertFalse(any(
            call.args[0].lstrip().upper().startswith("UPDATE")
            for call in self.connection.execute.call_args_list
        ))
        self.assertIs(self.connection.__exit__.call_args.args[0], RAGInputTooLargeError)

    def test_malformed_rewrite_is_rejected_without_saving_or_exposing_response(self) -> None:
        """빈 질문·잘못된 JSON·추가 필드가 있는 보완 응답을 정상 질문으로 처리하지 않는다."""
        self.connection.execute.return_value.fetchone.return_value = ([self.previous.model_dump()],)
        for text in ('{"question":" "}', "[]", '{"question":"valid","extra":true}', "private-rewrite-value"):
            with self.subTest(text=text):
                self.connection.execute.reset_mock()
                self.generate.return_value = LLMResponse(text=text)
                with self.assertRaises(LLMServiceError) as raised:
                    conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
                self.assertNotIn("private-rewrite-value", str(raised.exception))
                self.answer.assert_not_called()
                self.assertFalse(any(
                    call.args[0].lstrip().upper().startswith("UPDATE")
                    for call in self.connection.execute.call_args_list
                ))

    def test_failed_rewrite_count_or_answer_rolls_back_without_history_update(self) -> None:
        """AI·토큰 계산·검색 실패가 발생한 요청은 대화 저장을 완료하지 않는다."""
        self.connection.execute.return_value.fetchone.return_value = ([self.previous.model_dump()],)
        for operation, error in (
            (self.count, LLMServiceError("Offline count failure")),
            (self.generate, LLMServiceError("Offline rewrite failure")),
            (self.answer, SearchServiceError("Offline search failure")),
        ):
            with self.subTest(error=type(error).__name__, message=str(error)):
                self.connection.execute.reset_mock()
                operation.side_effect = error
                with self.assertRaises(type(error)):
                    conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
                operation.side_effect = None
                self.assertFalse(any(
                    call.args[0].lstrip().upper().startswith("UPDATE")
                    for call in self.connection.execute.call_args_list
                ))
                self.assertIs(self.connection.__exit__.call_args.args[0], type(error))

    def test_database_failure_hides_private_details(self) -> None:
        """DB 연결 실패를 내부 접속 문자열 없이 명시적인 세션 오류로 전달한다."""
        self.connect.side_effect = psycopg.OperationalError("private-conversation-dsn")
        with self.assertRaises(ConversationServiceError) as raised:
            conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
        self.assertNotIn("private-conversation-dsn", str(raised.exception))
        self.assertTrue(raised.exception.__suppress_context__)
        self.answer.assert_not_called()

    def test_invalid_stored_history_fails_without_exposing_or_overwriting_it(self) -> None:
        """손상된 저장 이력을 빈 대화로 숨기거나 덮어쓰지 않는다."""
        self.connection.execute.return_value.fetchone.return_value = ([{"private": "stored-secret"}],)
        with self.assertRaises(ConversationServiceError) as raised:
            conversations.answer_in_conversation(self.request, self.session_id, config=self.config)
        self.assertNotIn("stored-secret", str(raised.exception))
        self.answer.assert_not_called()
        self.assertFalse(any(
            call.args[0].lstrip().upper().startswith("UPDATE")
            for call in self.connection.execute.call_args_list
        ))


class ConversationStoreTests(unittest.TestCase):
    """대화 세션의 목록·조회·삭제가 보관 규칙과 식별자 계약을 지키는지 확인한다."""

    def setUp(self) -> None:
        """가짜 DB 트랜잭션과 실행 설정을 준비한다."""
        self.config = Settings(
            _env_file=None, database_password="offline-conversation-database-key",
            conversation_ttl_seconds=86400,
        )
        self.session_id = UUID(int=401)
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connect = self.enterContext(
            patch.object(conversations.psycopg, "connect", return_value=self.connection),
        )

    @staticmethod
    def turn(question: str) -> dict[str, Any]:
        """저장 형식의 대화 한 턴을 만든다."""
        return ConversationTurn(
            question=question, resolved_question=question, answer=f"{question}에 대한 답변",
        ).model_dump()

    def test_list_returns_recent_summaries_with_first_question_titles(self) -> None:
        """빈 이력 세션을 제외한 요약을 최근 갱신 순으로 만들고 만료 세션을 먼저 정리한다."""
        updated = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
        rows = [
            (self.session_id, [self.turn("첫 질문"), self.turn("둘째 질문")], updated),
            (UUID(int=402), [self.turn("다른 대화")], updated),
        ]
        self.connection.execute.side_effect = [
            MagicMock(),
            MagicMock(fetchall=MagicMock(return_value=rows)),
        ]
        summaries = conversations.list_conversations(config=self.config)
        self.assertEqual([
            (item.session_id, item.title, item.turn_count, item.updated_at) for item in summaries
        ], [
            (self.session_id, "첫 질문", 2, updated),
            (UUID(int=402), "다른 대화", 1, updated),
        ])
        deletes = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("DELETE")
        ]
        self.assertEqual(len(deletes), 1)
        self.assertIn("SKIP LOCKED", deletes[0].args[0].upper())
        selects = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("SELECT")
        ]
        self.assertEqual(len(selects), 1)
        self.assertIn("jsonb_array_length(history) > 0", selects[0].args[0])
        self.assertIn("ORDER BY updated_at DESC", selects[0].args[0])

    def test_list_rejects_malformed_history_without_exposing_it(self) -> None:
        """손상된 저장 이력을 빈 목록으로 숨기지 않고 명시적인 실패로 전달한다."""
        self.connection.execute.side_effect = [
            MagicMock(),
            MagicMock(fetchall=MagicMock(return_value=[
                (self.session_id, [{"private": "stored-secret"}], datetime(2026, 1, 2, tzinfo=timezone.utc)),
            ])),
        ]
        with self.assertRaises(ConversationServiceError) as raised:
            conversations.list_conversations(config=self.config)
        self.assertNotIn("stored-secret", str(raised.exception))
        self.assertTrue(raised.exception.__suppress_context__)

    def test_read_returns_turns_in_storage_order(self) -> None:
        """세션 이력을 저장 순서대로 반환하고 제목은 첫 질문으로 정한다."""
        self.connection.execute.return_value.fetchone.return_value = (
            [self.turn("첫 질문"), self.turn("둘째 질문")],
        )
        detail = conversations.read_conversation(self.session_id, config=self.config)
        self.assertEqual(detail.session_id, self.session_id)
        self.assertEqual(detail.title, "첫 질문")
        self.assertEqual([turn.question for turn in detail.turns], ["첫 질문", "둘째 질문"])
        read_sql = self.connection.execute.call_args.args[0].upper()
        self.assertIn("JSONB_ARRAY_LENGTH(HISTORY) > 0", read_sql)

    def test_read_missing_session_is_reported_as_not_found(self) -> None:
        """없거나 만료된 세션 조회를 찾을 수 없음으로 알린다."""
        self.connection.execute.return_value.fetchone.return_value = None
        with self.assertRaises(ConversationNotFoundError):
            conversations.read_conversation(self.session_id, config=self.config)

    def test_delete_removes_the_requested_session_only(self) -> None:
        """요청한 식별자 하나만 삭제 조건으로 전달한다."""
        self.connection.execute.return_value = MagicMock(rowcount=1)
        conversations.delete_conversation(self.session_id, config=self.config)
        deletes = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("DELETE")
        ]
        self.assertEqual(len(deletes), 1)
        self.assertEqual(deletes[0].args[1], (self.session_id,))

    def test_delete_missing_session_is_reported_as_not_found(self) -> None:
        """삭제 대상이 없으면 찾을 수 없음으로 알린다."""
        self.connection.execute.return_value = MagicMock(rowcount=0)
        with self.assertRaises(ConversationNotFoundError):
            conversations.delete_conversation(self.session_id, config=self.config)

    def test_create_inserts_empty_session_and_returns_identifier(self) -> None:
        """빈 이력 세션을 저장하고 발급한 식별자를 반환한다."""
        created = conversations.create_conversation(config=self.config)
        self.assertIsInstance(created, UUID)
        inserts = [
            call for call in self.connection.execute.call_args_list
            if call.args[0].lstrip().upper().startswith("INSERT")
        ]
        self.assertEqual(len(inserts), 1)
        self.assertEqual(inserts[0].args[1][0], created)
        self.assertEqual(inserts[0].args[1][1].obj, [])

    def test_database_failure_hides_connection_details(self) -> None:
        """DB 연결 실패를 접속 문자열 노출 없이 세션 오류로 전달한다."""
        self.connect.side_effect = psycopg.OperationalError("private-store-dsn")
        operations = (
            lambda: conversations.list_conversations(config=self.config),
            lambda: conversations.read_conversation(self.session_id, config=self.config),
            lambda: conversations.delete_conversation(self.session_id, config=self.config),
        )
        for operation in operations:
            with self.subTest(operation=operation):
                with self.assertRaises(ConversationServiceError) as raised:
                    operation()
                self.assertNotIn("private-store-dsn", str(raised.exception))
                self.assertTrue(raised.exception.__suppress_context__)


if __name__ == "__main__":
    unittest.main()
