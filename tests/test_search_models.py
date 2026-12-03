"""모델 파일과 네트워크를 사용하지 않고 로컬 검색 모델의 추론 계약을 검증한다."""

import os
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock, Mock, call, patch
from uuid import UUID

# 전역 설정을 가져올 때에도 실제 .env의 인증 정보를 읽지 않는다.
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
    from app.schemas import Source
    from app.services import ManualInputError, PipelineNotImplementedError, SearchServiceError
    from app.services.search_models import LocalSearchModels


class LocalSearchModelsTests(unittest.TestCase):
    """지연 로드, 벡터 추출, 재정렬 배치와 실패 전달을 확인한다."""

    def setUp(self) -> None:
        """작은 테스트 설정과 실제 라이브러리를 대체할 모의 모델을 준비한다."""
        self.config = Settings(
            _env_file=None,
            embedding_model="unit-test/encoder",
            reranker_model="unit-test/reranker",
            embedding_max_length=32,
            reranker_max_length=64,
            reranker_batch_size=2,
            manual_index_batch_size=2,
            model_device="cpu",
            qdrant_vector_size=3,
            llm_api_key=None,
            database_password=None,
            postgres_admin_password=None,
            qdrant_api_key=None,
        )
        self.torch = ModuleType("torch")
        self.torch.inference_mode = MagicMock()
        self.normalized = MagicMock()
        self.normalized.cpu.return_value.tolist.return_value = [[0.6, 0.8, 0.0]]
        self.normalize = Mock(return_value=self.normalized)
        self.torch.nn = SimpleNamespace(functional=SimpleNamespace(normalize=self.normalize))
        self.transformers = ModuleType("transformers")
        self.embedding_tokenizer = Mock(return_value={"input_ids": Mock()})
        self.reranker_tokenizer = Mock(return_value={"input_ids": Mock()})
        self.transformers.AutoTokenizer = Mock()
        self.transformers.AutoTokenizer.from_pretrained.side_effect = [
            self.embedding_tokenizer, self.reranker_tokenizer,
        ]
        self.hidden_state = MagicMock()
        self.embedding_model = Mock(return_value=SimpleNamespace(last_hidden_state=self.hidden_state))
        self.transformers.AutoModel = Mock()
        self.transformers.AutoModel.from_pretrained.return_value = self.embedding_model
        self.logits = Mock()
        self.reranker_model = Mock(return_value=SimpleNamespace(logits=self.logits))
        self.transformers.AutoModelForSequenceClassification = Mock()
        self.transformers.AutoModelForSequenceClassification.from_pretrained.return_value = (
            self.reranker_model
        )
        self.dependencies = patch.dict(sys.modules, {
            "torch": self.torch, "transformers": self.transformers,
        })
        self.dependencies.start()
        self.addCleanup(self.dependencies.stop)
        self.models = LocalSearchModels(self.config)

    def test_constructor_keeps_models_unloaded(self) -> None:
        """서버 시작 시 모델이나 토크나이저를 읽지 않는다."""
        self.transformers.AutoTokenizer.from_pretrained.assert_not_called()
        self.transformers.AutoModel.from_pretrained.assert_not_called()
        self.transformers.AutoModelForSequenceClassification.from_pretrained.assert_not_called()

    def test_embedding_uses_normalized_cls_and_cached_local_model(self) -> None:
        """CLS 토큰의 정규화 결과를 반환하고 로컬 모델을 한 번만 읽는다."""
        self.assertEqual(self.models.embed("설정 방법"), [0.6, 0.8, 0.0])
        self.assertEqual(self.models.embed("오류 조치"), [0.6, 0.8, 0.0])
        self.transformers.AutoModel.from_pretrained.assert_called_once_with(
            self.config.embedding_model, local_files_only=True, trust_remote_code=False,
        )
        self.transformers.AutoTokenizer.from_pretrained.assert_called_once_with(
            self.config.embedding_model, local_files_only=True, trust_remote_code=False,
        )
        self.hidden_state.__getitem__.assert_has_calls([call((slice(None), 0))] * 2)
        self.normalize.assert_called_with(self.hidden_state.__getitem__.return_value, p=2, dim=1)
        self.embedding_tokenizer.assert_called_with(
            ["오류 조치"], padding=True, truncation=True, max_length=32, return_tensors="pt",
        )
        self.embedding_model.to.assert_called_once_with("cpu")
        self.embedding_model.eval.assert_called_once_with()
        self.assertEqual(self.torch.inference_mode.call_count, 2)

    def test_concurrent_embedding_loads_the_model_once(self) -> None:
        """동시에 들어온 질문도 대용량 임베딩 모델을 중복 로드하지 않는다."""
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(self.models.embed, ["첫 질문", "다음 질문"]))
        self.assertEqual(results, [[0.6, 0.8, 0.0], [0.6, 0.8, 0.0]])
        self.transformers.AutoModel.from_pretrained.assert_called_once()

    def test_embedding_dimension_mismatch_is_explicit(self) -> None:
        """Qdrant 차원과 다른 벡터를 검색에 넘기지 않는다."""
        self.models.config = self.config.model_copy(update={"qdrant_vector_size": 4})
        with self.assertRaisesRegex(SearchServiceError, "벡터 크기"):
            self.models.embed("설정 방법")

    def test_count_tokens_loads_only_the_cached_local_tokenizer(self) -> None:
        """특수 토큰을 포함해 길이를 계산하고 문서 분할만으로 모델 가중치를 읽지 않는다."""
        self.embedding_tokenizer.encode.return_value = [0, 10, 11, 2]
        self.assertEqual(self.models.count_embedding_tokens("한글 원문"), 4)
        self.assertEqual(self.models.count_embedding_tokens("다른 원문"), 4)
        self.embedding_tokenizer.encode.assert_called_with("다른 원문", add_special_tokens=True)
        self.transformers.AutoTokenizer.from_pretrained.assert_called_once_with(
            self.config.embedding_model, local_files_only=True, trust_remote_code=False,
        )
        self.transformers.AutoModel.from_pretrained.assert_not_called()

    def test_document_embedding_reuses_tokenizer_and_preserves_input(self) -> None:
        """분할 때 읽은 토크나이저를 재사용하고 문서를 잘라내지 않고 임베딩한다."""
        self.embedding_tokenizer.encode.return_value = [0, 10, 2]
        self.embedding_tokenizer.return_value["input_ids"].shape = (1, 3)
        self.models.count_embedding_tokens("문서 본문")
        self.assertEqual(self.models.embed("문서 본문", truncate=False), [0.6, 0.8, 0.0])
        self.embedding_tokenizer.assert_called_with(
            ["문서 본문"], padding=True, truncation=False, max_length=None, return_tensors="pt",
        )
        self.transformers.AutoTokenizer.from_pretrained.assert_called_once()

    def test_document_embedding_rejects_oversized_input_before_model_load(self) -> None:
        """토큰 한도를 넘는 문서가 잘린 벡터나 모델 오류로 저장되는 것을 막는다."""
        self.embedding_tokenizer.return_value["input_ids"].shape = (1, 33)
        with self.assertRaises(ManualInputError):
            self.models.embed("긴 본문", truncate=False)
        self.transformers.AutoModel.from_pretrained.assert_not_called()

    def test_document_batches_preserve_input_vector_order_without_truncation(self) -> None:
        """설정한 배치마다 한 번 추론하며 서로 다른 길이의 문서와 결과 순서를 보존한다."""
        self.embedding_tokenizer.return_value["input_ids"].shape = (2, 8)
        vectors = [[0.6, 0.8, 0.0], [0.0, 0.6, 0.8], [0.8, 0.0, 0.6]]
        self.normalized.cpu.return_value.tolist.side_effect = [vectors[:2], vectors[2:]]
        self.assertEqual(self.models.embed_many(["첫 본문", "두 번째 문서 본문", "셋째 본문"]), vectors)
        self.embedding_tokenizer.assert_has_calls([
            call(["첫 본문", "두 번째 문서 본문"], padding=True, truncation=False, max_length=None, return_tensors="pt"),
            call(["셋째 본문"], padding=True, truncation=False, max_length=None, return_tensors="pt"),
        ])
        self.assertEqual(self.embedding_model.call_count, 2)
        self.transformers.AutoModel.from_pretrained.assert_called_once()

    def test_document_batch_rejects_wrong_vector_count(self) -> None:
        """입력 일부의 벡터가 누락되면 정상 결과로 저장하지 않는다."""
        self.embedding_tokenizer.return_value["input_ids"].shape = (2, 8)
        with self.assertRaisesRegex(SearchServiceError, "벡터 개수"):
            self.models.embed_many(["첫 본문", "둘째 본문"])

    def test_empty_document_batch_does_not_load_models(self) -> None:
        """등록할 청크가 없으면 토크나이저나 모델을 읽지 않는다."""
        self.assertEqual(self.models.embed_many([]), [])
        self.transformers.AutoTokenizer.from_pretrained.assert_not_called()
        self.transformers.AutoModel.from_pretrained.assert_not_called()

    def test_reranking_preserves_pair_and_batch_order(self) -> None:
        """제조사·장비 정보 없이 질문·본문 쌍을 평가하고 배치와 점수 순서를 유지한다."""
        self.transformers.AutoTokenizer.from_pretrained.side_effect = None
        self.transformers.AutoTokenizer.from_pretrained.return_value = self.reranker_tokenizer
        self.logits.view.return_value.float.return_value.sigmoid.return_value.cpu.return_value.tolist.side_effect = [
            [0.9, 0.2], [0.7], [0.5],
        ]
        sources = [
            Source(
                manual_id=UUID(int=1), chunk_id=UUID(int=index + 1), title="테스트 매뉴얼",
                page_number=index + 1, content=content,
            )
            for index, content in enumerate(["첫 본문", "둘째 본문", "셋째 본문"])
        ]
        self.assertEqual(self.models.rerank("질문", sources), [0.9, 0.2, 0.7])
        self.assertEqual(self.models.rerank("후속 질문", sources[:1]), [0.5])
        self.reranker_tokenizer.assert_has_calls([
            call(
                [("질문", "첫 본문"), ("질문", "둘째 본문")], padding=True,
                truncation=True, max_length=64, return_tensors="pt",
            ),
            call(
                [("질문", "셋째 본문")], padding=True,
                truncation=True, max_length=64, return_tensors="pt",
            ),
            call(
                [("후속 질문", "첫 본문")], padding=True,
                truncation=True, max_length=64, return_tensors="pt",
            ),
        ])
        self.transformers.AutoModelForSequenceClassification.from_pretrained.assert_called_once_with(
            self.config.reranker_model, local_files_only=True, trust_remote_code=False,
        )
        self.reranker_model.eval.assert_called_once_with()
        self.assertEqual(self.logits.view.call_args_list, [call(-1)] * 3)

    def test_empty_candidates_do_not_load_models(self) -> None:
        """검색 후보가 없으면 모델을 읽지 않고 정상적인 빈 점수 목록을 반환한다."""
        self.assertEqual(self.models.rerank("질문", []), [])
        self.transformers.AutoTokenizer.from_pretrained.assert_not_called()
        self.transformers.AutoModelForSequenceClassification.from_pretrained.assert_not_called()

    def test_missing_dependency_has_installation_guidance(self) -> None:
        """추론 의존성이 없으면 미구현 상태와 설치 안내를 전달한다."""
        with (
            patch.dict(sys.modules, {"torch": None}),
            self.assertRaisesRegex(PipelineNotImplementedError, "requirements-inference.txt"),
        ):
            self.models.embed("질문")

    def test_load_failure_hides_internal_details_and_allows_retry(self) -> None:
        """로드 실패의 내부 경로를 숨기며 실패한 모델을 캐시에 저장하지 않는다."""
        private_detail = "private-model-location"
        self.transformers.AutoModel.from_pretrained.side_effect = OSError(private_detail)
        with self.assertRaises(SearchServiceError) as failure:
            self.models.embed("질문")
        self.assertNotIn(private_detail, str(failure.exception))
        self.assertIsNone(failure.exception.__cause__)
        self.transformers.AutoTokenizer.from_pretrained.side_effect = None
        self.transformers.AutoTokenizer.from_pretrained.return_value = self.embedding_tokenizer
        self.transformers.AutoModel.from_pretrained.side_effect = None
        self.assertEqual(self.models.embed("재시도"), [0.6, 0.8, 0.0])
        self.assertEqual(self.transformers.AutoModel.from_pretrained.call_count, 2)


if __name__ == "__main__":
    unittest.main()
