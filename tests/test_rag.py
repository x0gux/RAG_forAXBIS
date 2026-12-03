"""가짜 검색 저장소·모델·AI로 자동 근거 선택과 제한된 추가 검색을 검증한다."""

import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import UUID

from httpx import Headers
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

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
    from app.schemas import (
        AnthropicSelection,
        LLMRequest,
        LLMResponse,
        LLMSelection,
        ManualMetadata,
        OpenAISelection,
        QuestionRequest,
        RankedSource,
        Source,
    )
    from app.services import LLMConfigurationError, LLMServiceError, RAGInputTooLargeError, SearchServiceError, rag


class AutomaticRAGTests(unittest.TestCase):
    """자동 검색의 출처·토큰·추가 검색 한도와 미등록 시 일반 AI 답변을 검증한다."""

    def setUp(self) -> None:
        """외부 접속과 로컬 모델 실행을 전부 대체하는 가짜 의존성을 준비한다."""
        self.config = Settings(
            _env_file=None,
            rag_candidate_limit=20,
            rag_max_candidates=60,
            rag_max_input_tokens=1000,
            rag_max_output_tokens=128,
            rag_max_additional_searches=2,
            rag_min_relevance_score=0.1,
        )
        self.request = QuestionRequest(question="통신 포트를 어떻게 설정하나요?")
        self.sources = [
            Source(
                manual_id=UUID(int=1000), chunk_id=UUID(int=index + 1),
                title="Offline manual", page_number=index + 1,
                content=f"Offline evidence {index + 1}",
            )
            for index in range(60)
        ]
        self.points = [
            SimpleNamespace(
                id=str(source.chunk_id),
                payload=source.model_dump(mode="json", exclude={"chunk_id"}),
            )
            for source in self.sources
        ]
        self.client = MagicMock()
        self.client.collection_exists.return_value = True
        self.client.count.return_value = SimpleNamespace(count=len(self.sources))
        self.client.scroll.return_value = ([], None)
        self.client.query_points.return_value = SimpleNamespace(points=self.points[:1])
        self.sdk = self.enterContext(patch.object(rag, "QdrantClient", return_value=self.client))
        self.committed_manual_ids = [str(self.sources[0].manual_id)]
        self.index = self.enterContext(patch.object(
            rag, "ensure_index", side_effect=self.index_snapshot,
        ))
        self.embed = self.enterContext(patch.object(rag.search_models, "embed", return_value=[1.0]))
        self.rerank = self.enterContext(
            patch.object(rag.search_models, "rerank", side_effect=self.relevance_scores),
        )
        self.counter = self.enterContext(patch.object(rag, "count_input_tokens", return_value=100))
        self.generate = self.enterContext(patch.object(rag, "generate_text"))
        self.sufficient = {
            "sufficient": True, "answer": "설정 항목에서 통신 포트를 지정하세요.",
            "source_ids": [str(self.sources[0].chunk_id)], "next_query": None,
        }
        self.insufficient = {
            "sufficient": False, "answer": None, "source_ids": [],
            "next_query": "communication port parameter",
        }
        self.generate.return_value = LLMResponse(text=json.dumps(self.sufficient))

    def relevance_scores(self, query: str, sources: list[Source]) -> list[float]:
        """후보 개수와 일치하는 고정 관련도 점수를 가짜 모델에서 반환한다."""
        return [0.9] * len(sources)

    def index_snapshot(self, client: QdrantClient, *, config: Settings, force: bool = False) -> tuple[str, list[str]]:
        """검색 흐름 테스트가 실제 저장소를 점검하지 않도록 커밋된 문서 목록을 고정한다."""
        return config.qdrant_collection, self.committed_manual_ids

    def test_sufficient_evidence_searches_all_manuals_and_returns_only_cited_sources(self) -> None:
        """전체 매뉴얼에서 검색하고 AI가 실제 전달받아 인용한 출처만 반환한다."""
        self.client.query_points.return_value = SimpleNamespace(points=self.points[:2])
        result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.answer, self.sufficient["answer"])
        self.assertEqual(result.answer_mode, "manual")
        self.assertEqual(result.sources, self.sources[:1])
        self.embed.assert_called_once_with(self.request.question)
        self.generate.assert_called_once()
        query = self.client.query_points.call_args.kwargs
        self.assertEqual(query["limit"], 20)
        self.assertEqual(query["query_filter"].must[0].key, "manual_id")
        self.client.count.assert_called_once_with(
            collection_name=self.config.qdrant_collection,
            count_filter=query["query_filter"], exact=True,
        )
        sent = self.generate.call_args.args[0]
        body = json.loads(sent.messages[-1].content)
        self.assertEqual(sent.response_format, "json")
        self.assertEqual(sent.max_output_tokens, 128)
        self.assertEqual(body["question"], self.request.question)
        self.assertEqual(len(body["sources"]), 2)
        self.client.close.assert_called_once()

    def test_stored_metadata_reaches_evidence_and_cited_sources(self) -> None:
        """검색에서 읽은 장비·문서 버전을 AI 판단 입력과 실제 인용 출처에 보존한다."""
        metadata = ManualMetadata(
            manufacturers=["Offline Robotics"], robot_models=["R-10", "R-20"], manual_versions=["2.1"],
        )
        self.points[0].payload["metadata"] = metadata.model_dump()
        result = rag.answer_question(self.request, config=self.config)
        evidence = json.loads(self.generate.call_args.args[0].messages[-1].content)
        self.assertEqual(evidence["sources"][0]["metadata"], metadata.model_dump())
        self.assertEqual(result.sources[0].metadata, metadata)

    def test_manual_answer_uses_ui_selection_for_evidence_count_and_generation(self) -> None:
        """선택한 Claude 모델과 전용 옵션을 근거 선택의 모든 계산과 최종 생성에 전달한다."""
        selection = AnthropicSelection(
            model="offline-ui-claude", api_key="offline-ui-private-key", effort="low",
        )
        request = QuestionRequest(question=self.request.question, llm=selection)
        with patch.object(rag, "select_evidence", wraps=rag.select_evidence) as select:
            result = rag.answer_question(request, config=self.config)
        self.assertEqual(result.answer_mode, "manual")
        self.assertIs(select.call_args.kwargs["selection"], selection)
        self.assertGreater(len(self.counter.call_args_list), 1)
        for operation in [*self.counter.call_args_list, *self.generate.call_args_list]:
            self.assertIs(operation.kwargs["selection"], selection)
            self.assertNotIn("offline-ui-private-key", operation.args[0].model_dump_json())

    def test_general_answer_uses_ui_provider_specific_options(self) -> None:
        """매뉴얼이 없어도 OpenAI 선택과 전용 추론 수준을 토큰 계산과 생성에 동일하게 전달한다."""
        self.committed_manual_ids = []
        self.generate.return_value = LLMResponse(text="오프라인 일반 답변")
        selection = OpenAISelection(
            model="offline-ui-openai", api_key="offline-ui-private-key", reasoning_effort="medium",
        )
        request = QuestionRequest(question=self.request.question, llm=selection)
        result = rag.answer_question(request, config=self.config)
        self.assertEqual(result.answer_mode, "general")
        self.assertIs(self.counter.call_args.kwargs["selection"], selection)
        self.assertIs(self.generate.call_args.kwargs["selection"], selection)
        self.assertEqual(self.counter.call_args.args[0], self.generate.call_args.args[0])
        self.assertNotIn("offline-ui-private-key", self.generate.call_args.args[0].model_dump_json())

    def test_equipment_scope_survives_additional_queries(self) -> None:
        """추가 검색어가 장비명을 생략해도 원질문의 장비 조건과 중복 제외를 유지한다."""
        self.client.scroll.return_value = ([SimpleNamespace(payload={"metadata": {
            "manufacturers": ["Offline Robotics"], "robot_models": ["R-10"],
        }})], None)
        self.client.query_points.side_effect = [
            SimpleNamespace(points=self.points[:1]), SimpleNamespace(points=self.points[1:2]),
        ]
        self.generate.side_effect = [
            LLMResponse(text=json.dumps(self.insufficient)),
            LLMResponse(text=json.dumps(self.sufficient)),
        ]
        rag.answer_question(QuestionRequest(question="Offline Robotics R-10 통신 설정"), config=self.config)
        first, second = [call.kwargs["query_filter"] for call in self.client.query_points.call_args_list]
        self.assertIsNotNone(first)
        self.assertEqual(second.must, [first])
        self.assertEqual(second.must_not[0].has_id, [str(self.sources[0].chunk_id)])

    def test_misused_clarification_falls_back_to_additional_search(self) -> None:
        """충돌 출처 없이 채운 확인 질문은 무시하고 추가 검색으로 진행한다."""
        self.client.scroll.return_value = ([SimpleNamespace(payload={"metadata": {
            "manufacturers": ["Offline Robotics"], "robot_models": ["R-10"],
        }})], None)
        self.client.query_points.side_effect = [
            SimpleNamespace(points=self.points[:1]), SimpleNamespace(points=self.points[1:2]),
        ]
        misused = {
            "sufficient": False, "answer": None, "source_ids": [],
            "next_query": "R-10 데이터 제공 기능을 알려주세요.",
            "clarification": "소스가 라이선스 문서와 기술 문서로 섞여 있어 확인이 필요합니다.",
            "conflict_source_ids": [],
        }
        self.generate.side_effect = [
            LLMResponse(text=json.dumps(misused)),
            LLMResponse(text=json.dumps(self.sufficient)),
        ]
        result = rag.answer_question(
            QuestionRequest(question="Offline Robotics R-10 제공 기능"), config=self.config,
        )
        self.assertEqual(result.answer_mode, "manual")
        self.assertEqual(result.answer, self.sufficient["answer"])

    def test_keyword_and_dense_candidates_share_one_budget(self) -> None:
        """정확 검색과 벡터 후보를 중복 없이 합치고 전체 후보 한도를 넘기지 않는다."""
        self.client.query_points.return_value = SimpleNamespace(points=self.points[:3])
        config = self.config.model_copy(update={"rag_candidate_limit": 2, "rag_max_candidates": 2})
        with patch.object(rag, "find_keyword_points", return_value=self.points[1:2]) as exact:
            rag.answer_question(QuestionRequest(question="P100 설정"), config=config)
        body = json.loads(self.generate.call_args.args[0].messages[-1].content)
        self.assertEqual([item["chunk_id"] for item in body["sources"]], [
            str(self.sources[1].chunk_id), str(self.sources[0].chunk_id),
        ])
        self.assertFalse(body["can_search_more"])
        self.assertEqual(exact.call_args.args[5], 2)

    def test_neighbor_context_uses_remaining_candidate_and_input_budgets(self) -> None:
        """주변 청크도 남은 후보 한도와 최종 입력 토큰 계산에 포함한다."""
        ranked = [RankedSource(source=source, score=0.9) for source in self.sources[:2]]
        with patch.object(rag, "expand_neighbors", return_value=ranked) as expand:
            rag.answer_question(self.request, config=self.config)
        self.assertEqual(expand.call_args.args[3], self.config.rag_max_candidates - 1)
        body = json.loads(self.generate.call_args.args[0].messages[-1].content)
        self.assertEqual(len(body["sources"]), 2)
        counted = [call.args[0] for call in self.counter.call_args_list]
        self.assertEqual(counted[-1].messages, self.generate.call_args.args[0].messages)

    def test_conflicting_sources_return_a_clarification_with_actual_evidence(self) -> None:
        """AI가 확인한 충돌을 일반 정답으로 바꾸지 않고 실제 근거와 확인 질문으로 전달한다."""
        self.client.query_points.return_value = SimpleNamespace(points=self.points[:2])
        self.generate.return_value = LLMResponse(text=json.dumps({
            **self.insufficient, "next_query": None,
            "clarification": "두 문서의 설정값이 다릅니다. 적용 버전을 알려 주세요.",
            "conflict_source_ids": [str(source.chunk_id) for source in self.sources[:2]],
        }))
        result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.sources, self.sources[:2])
        self.assertIn("설정값이 다릅니다", result.answer)
        self.assertEqual(self.client.query_points.call_count, 1)
        invalid = json.loads(self.generate.return_value.text)
        invalid["conflict_source_ids"][-1] = str(UUID(int=9999))
        self.generate.return_value = LLMResponse(text=json.dumps(invalid))
        with self.assertRaises(LLMServiceError):
            rag.answer_question(self.request, config=self.config)

    def test_empty_collection_generates_general_answer_without_loading_search_models(self) -> None:
        """등록 문서가 없으면 검색 모델 없이 질문을 일반 AI에 보내고 출처 없는 답변을 받는다."""
        self.committed_manual_ids = []
        self.client.count.return_value = SimpleNamespace(count=0)
        self.generate.return_value = LLMResponse(text="일반 지식에 따른 테스트 답변")
        result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.answer, "일반 지식에 따른 테스트 답변")
        self.assertEqual(result.answer_mode, "general")
        self.assertEqual(result.sources, [])
        self.embed.assert_not_called()
        self.rerank.assert_not_called()
        self.counter.assert_called_once()
        self.generate.assert_called_once()
        sent = self.generate.call_args.args[0]
        self.assertEqual(sent.response_format, "text")
        self.assertEqual(sent.max_output_tokens, self.config.rag_max_output_tokens)
        self.assertEqual(sent.messages[-1].content, self.request.question)
        self.assertEqual(sent.messages[0].role, "system")
        self.assertEqual(self.counter.call_args.args[0], sent)
        self.client.query_points.assert_not_called()
        self.client.close.assert_called_once()

    def test_missing_collection_generates_general_answer_without_creating_a_collection(self) -> None:
        """커밋된 문서가 없으면 검색 색인 유무와 관계없이 일반 답변을 받는다."""
        self.committed_manual_ids = []
        storage = QdrantClient(":memory:")
        self.addCleanup(storage.close)
        self.generate.return_value = LLMResponse(text="매뉴얼이 없는 경우의 일반 답변")
        with patch.object(rag, "QdrantClient", return_value=storage):
            result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.answer, "매뉴얼이 없는 경우의 일반 답변")
        self.assertEqual(result.answer_mode, "general")
        self.assertEqual(result.sources, [])
        self.embed.assert_not_called()
        self.rerank.assert_not_called()
        self.generate.assert_called_once()

    def test_missing_collection_skips_count_and_search(self) -> None:
        """등록 문서가 없으면 없는 검색 컬렉션을 조회하지 않는다."""
        self.committed_manual_ids = []
        self.client.collection_exists.return_value = False
        self.generate.return_value = LLMResponse(text="일반 답변")
        result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.answer_mode, "general")
        self.client.count.assert_not_called()
        self.client.query_points.assert_not_called()
        self.client.close.assert_called_once()

    def test_general_answer_obeys_input_token_limit(self) -> None:
        """매뉴얼 없는 질문도 필수 지시를 포함한 입력 한도를 넘으면 생성 전에 거부한다."""
        self.committed_manual_ids = []
        self.client.count.return_value = SimpleNamespace(count=0)
        self.counter.return_value = self.config.rag_max_input_tokens + 1
        with self.assertRaises(RAGInputTooLargeError):
            rag.answer_question(self.request, config=self.config)
        self.generate.assert_not_called()
        self.client.close.assert_called_once()

    def test_general_answer_requires_valid_llm_configuration(self) -> None:
        """일반 답변에 필요한 AI 설정이 없으면 고정 문구나 성공 응답으로 바꾸지 않는다."""
        self.committed_manual_ids = []
        self.client.count.return_value = SimpleNamespace(count=0)
        self.counter.side_effect = LLMConfigurationError("AI 설정 테스트 오류")
        with self.assertRaises(LLMConfigurationError):
            rag.answer_question(self.request, config=self.config)
        self.generate.assert_not_called()
        self.client.close.assert_called_once()

    def test_general_generation_failure_is_not_hidden(self) -> None:
        """일반 AI 호출이 실패하면 원래 서비스 오류를 전달하고 검색 연결을 닫는다."""
        self.committed_manual_ids = []
        self.client.count.return_value = SimpleNamespace(count=0)
        self.generate.side_effect = LLMServiceError("AI 호출 테스트 오류")
        with self.assertRaises(LLMServiceError):
            rag.answer_question(self.request, config=self.config)
        self.client.close.assert_called_once()

    def test_index_recovery_failure_does_not_generate_a_general_answer(self) -> None:
        """저장 문서의 색인 장애를 문서 없음으로 처리해 일반 답변을 만들지 않는다."""
        self.index.side_effect = SearchServiceError("색인 복구 테스트 오류")
        with self.assertRaises(SearchServiceError):
            rag.answer_question(self.request, config=self.config)
        self.generate.assert_not_called()
        self.client.close.assert_called_once()

    def test_empty_cached_index_is_immediately_audited_before_answering(self) -> None:
        """등록 문서의 색인이 사라지면 점검 간격을 기다리지 않고 즉시 복구를 확인한다."""
        self.client.count.side_effect = [SimpleNamespace(count=0), SimpleNamespace(count=1)]
        result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.answer_mode, "manual")
        self.assertTrue(self.index.call_args.kwargs["force"])
        self.client.count.side_effect = None
        self.client.count.return_value = SimpleNamespace(count=0)
        self.generate.reset_mock()
        with self.assertRaises(SearchServiceError):
            rag.answer_question(self.request, config=self.config)
        self.generate.assert_not_called()

    def test_search_connection_and_authentication_errors_do_not_generate_general_answers(self) -> None:
        """연결·인증 장애를 매뉴얼 미등록으로 처리하여 일반 AI 답변으로 숨기지 않는다."""
        for method, error in (
            ("collection_exists", ResponseHandlingException(ConnectionError("offline"))),
            ("count", UnexpectedResponse(401, "Unauthorized", b"test-vector-key", Headers())),
            ("query_points", ResponseHandlingException(ConnectionError("offline"))),
        ):
            with self.subTest(method=method):
                self.client.close.reset_mock()
                getattr(self.client, method).side_effect = error
                with self.assertRaises(SearchServiceError):
                    rag.answer_question(self.request, config=self.config)
                getattr(self.client, method).side_effect = None
                self.generate.assert_not_called()
                self.client.close.assert_called_once()

    def test_empty_search_results_do_not_generate_an_answer(self) -> None:
        """컬렉션에 자료가 있어도 검색 결과가 비어 있으면 AI 답변을 만들지 않는다."""
        self.client.query_points.return_value = SimpleNamespace(points=[])
        result = rag.answer_question(self.request, config=self.config)
        self.assertTrue(result.answer)
        self.assertEqual(result.answer_mode, "manual")
        self.assertEqual(result.sources, [])
        self.rerank.assert_not_called()
        self.generate.assert_not_called()
        self.client.close.assert_called_once()

    def test_low_relevance_does_not_send_evidence_to_ai(self) -> None:
        """관련도 기준에 못 미치는 후보를 AI에게 보내 근거로 사용하지 않는다."""
        self.rerank.side_effect = None
        self.rerank.return_value = [0.01]
        result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.sources, [])
        self.generate.assert_not_called()
        self.client.close.assert_called_once()

    def test_additional_search_uses_next_query_and_excludes_duplicate_points(self) -> None:
        """추가 검색어와 기존 ID 제외 조건을 쓰고 중복 결과는 근거에서 제거한다."""
        self.client.query_points.side_effect = [
            SimpleNamespace(points=self.points[:1]),
            SimpleNamespace(points=[self.points[0], self.points[1]]),
        ]
        second_answer = {**self.sufficient, "source_ids": [str(self.sources[1].chunk_id)]}
        self.generate.side_effect = [
            LLMResponse(text=json.dumps(self.insufficient)),
            LLMResponse(text=json.dumps(second_answer)),
        ]
        result = rag.answer_question(self.request, config=self.config)
        self.assertEqual(result.sources, self.sources[1:2])
        self.assertEqual(self.embed.call_args_list[1].args[0], self.insufficient["next_query"])
        second_filter = self.client.query_points.call_args_list[1].kwargs["query_filter"]
        self.assertIsNotNone(second_filter.must)
        excluded = {str(point_id) for condition in second_filter.must_not for point_id in condition.has_id}
        self.assertIn(str(self.sources[0].chunk_id), excluded)
        body = json.loads(self.generate.call_args_list[1].args[0].messages[-1].content)
        ids = [source["chunk_id"] for source in body["sources"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {str(source.chunk_id) for source in self.sources[:2]})
        self.client.close.assert_called_once()

    def test_missing_next_query_reuses_the_original_question(self) -> None:
        """AI가 추가 검색어를 제시하지 않으면 원질문으로 새 후보를 검색한다."""
        self.client.query_points.side_effect = [
            SimpleNamespace(points=self.points[:1]), SimpleNamespace(points=self.points[1:2]),
        ]
        self.generate.side_effect = [
            LLMResponse(text=json.dumps({**self.insufficient, "next_query": None})),
            LLMResponse(text=json.dumps(self.sufficient)),
        ]
        rag.answer_question(self.request, config=self.config)
        self.assertEqual([call.args[0] for call in self.embed.call_args_list], [self.request.question] * 2)

    def test_qdrant_searches_legacy_payloads_and_excludes_seen_sources(self) -> None:
        """새 메타데이터가 없는 이전 문서도 검색하고 출처를 중복 인용하지 않는다."""
        storage = QdrantClient(":memory:")
        self.addCleanup(storage.close)
        collection = "offline-manual-fixture"
        storage.create_collection(
            collection, vectors_config=models.VectorParams(size=2, distance=models.Distance.COSINE),
        )
        points = []
        for index, source in enumerate(self.sources[:3]):
            data = source.model_dump(mode="json", exclude={"chunk_id"})
            data.pop("metadata")
            if index == 2:
                data.update({"manufacturer": "Legacy maker", "equipment_model": "Legacy equipment"})
            points.append(models.PointStruct(
                id=str(source.chunk_id), vector=[1.0, index * 0.1], payload=data,
            ))
        orphan = self.sources[0].model_copy(update={"manual_id": UUID(int=9998), "chunk_id": UUID(int=9999)})
        points.append(models.PointStruct(
            id=str(orphan.chunk_id), vector=[1.0, 0.0], payload=orphan.model_dump(mode="json"),
        ))
        storage.upsert(collection, points=points, wait=True)
        config = self.config.model_copy(update={
            "qdrant_collection": collection, "qdrant_vector_size": 2, "rag_candidate_limit": 1,
        })
        self.embed.return_value = [1.0, 0.0]
        self.generate.side_effect = [
            LLMResponse(text=json.dumps(self.insufficient)),
            LLMResponse(text=json.dumps(self.insufficient)),
            LLMResponse(text=json.dumps({
                **self.sufficient, "source_ids": [str(self.sources[2].chunk_id)],
            })),
        ]
        with patch.object(rag, "QdrantClient", return_value=storage):
            result = rag.answer_question(self.request, config=config)
        self.assertEqual(result.sources, self.sources[2:3])
        self.assertEqual(result.sources[0].metadata, ManualMetadata())
        contexts = [
            json.loads(call.args[0].messages[-1].content) for call in self.generate.call_args_list
        ]
        self.assertEqual([len(context["sources"]) for context in contexts], [1, 2, 3])
        self.assertEqual([context["can_search_more"] for context in contexts], [True, True, False])
        self.assertEqual(
            {source["chunk_id"] for source in contexts[2]["sources"]},
            {str(source.chunk_id) for source in self.sources[:3]},
        )

    def test_additional_search_limit_stops_without_unsupported_answer(self) -> None:
        """추가 검색 두 번과 전체 후보 한도를 지키고 충분하지 않은 답변은 반환하지 않는다."""
        self.client.query_points.side_effect = [
            SimpleNamespace(points=self.points[start:start + 20]) for start in (0, 20, 40)
        ]
        self.generate.return_value = LLMResponse(text=json.dumps(self.insufficient))
        result = rag.answer_question(self.request, config=self.config)
        self.assertTrue(result.answer)
        self.assertEqual(result.sources, [])
        self.assertEqual(self.client.query_points.call_count, 3)
        self.assertEqual(self.generate.call_count, 3)
        self.assertEqual(sum(call.kwargs["limit"] for call in self.client.query_points.call_args_list), 60)
        final_body = json.loads(self.generate.call_args_list[-1].args[0].messages[-1].content)
        self.assertFalse(final_body["can_search_more"])
        self.client.close.assert_called_once()

    def test_candidate_budget_reduces_the_last_query_limit(self) -> None:
        """전체 후보 잔여량이 한 번의 검색량보다 작으면 남은 수만 요청한다."""
        self.client.query_points.side_effect = [
            SimpleNamespace(points=self.points[:20]), SimpleNamespace(points=self.points[20:25]),
        ]
        self.generate.return_value = LLMResponse(text=json.dumps(self.insufficient))
        config = self.config.model_copy(update={"rag_max_candidates": 25})
        result = rag.answer_question(self.request, config=config)
        self.assertEqual(result.sources, [])
        self.assertEqual([call.kwargs["limit"] for call in self.client.query_points.call_args_list], [20, 5])
        self.assertEqual(self.generate.call_count, 2)

    def test_invalid_stored_payload_fails_and_closes_client(self) -> None:
        """깨진 저장소 출처를 무시하거나 유효한 근거로 위장하지 않는다."""
        self.client.query_points.return_value = SimpleNamespace(points=[
            SimpleNamespace(id=str(self.sources[0].chunk_id), payload={"content": "Broken source"}),
        ])
        with self.assertRaises(SearchServiceError):
            rag.answer_question(self.request, config=self.config)
        self.generate.assert_not_called()
        self.client.close.assert_called_once()

    def test_invalid_decision_or_unknown_citation_is_rejected(self) -> None:
        """잘못된 JSON·충분성 계약·전달되지 않은 출처 ID를 답변으로 허용하지 않는다."""
        for text in (
            "not valid JSON",
            json.dumps({"sufficient": True}),
            json.dumps({**self.sufficient, "source_ids": [str(UUID(int=9999))]}),
        ):
            with self.subTest(text=text):
                self.client.close.reset_mock()
                self.generate.return_value = LLMResponse(text=text)
                with self.assertRaises(LLMServiceError):
                    rag.answer_question(self.request, config=self.config)
                self.client.close.assert_called_once()

    def test_token_budget_selects_the_largest_ranked_prefix(self) -> None:
        """메시지 전체의 정확한 토큰 수를 계산해 한도에 들어오는 상위 근거만 선택한다."""
        def exact_count(
            request: LLMRequest, *, selection: LLMSelection | None = None, config: Settings,
        ) -> int:
            """테스트에서는 메시지 고정 비용과 출처별 비용을 정확한 계산값으로 사용한다."""
            body = json.loads(request.messages[-1].content)
            return 100 + len(body["sources"]) * 200

        self.counter.side_effect = exact_count
        ranked = [RankedSource(source=source, score=0.9) for source in self.sources[:5]]
        config = self.config.model_copy(update={"rag_max_input_tokens": 500})
        request, selected = rag.select_evidence(
            self.request.question, ranked, True, config=config,
        )
        self.assertEqual(selected, self.sources[:2])
        self.assertEqual(exact_count(request, config=config), 500)
        self.assertEqual(request.response_format, "json")
        self.generate.assert_not_called()

    def test_oversized_question_fails_before_generating(self) -> None:
        """질문과 필수 지시만으로 토큰 한도를 넘으면 출처를 잘라 성공시키지 않는다."""
        self.counter.return_value = self.config.rag_max_input_tokens + 1
        with self.assertRaises(RAGInputTooLargeError):
            rag.select_evidence(self.request.question, [], False, config=self.config)
        self.generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
