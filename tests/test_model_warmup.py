"""모델 워밍업 재시도 동작을 검증한다."""

import unittest
from unittest.mock import Mock, patch

from app.services import model_warmup


class ModelWarmupTests(unittest.TestCase):
    """문서 유무와 모델 로딩 실패에 따른 워밍업 분기를 확인한다."""

    def test_skips_when_no_documents_are_registered(self) -> None:
        """등록 문서가 없으면 모델을 읽지 않는다."""
        with (
            patch.object(model_warmup, "registered_document_count", return_value=0),
            patch.object(model_warmup.search_models, "embed") as embed,
        ):
            model_warmup.warm_models_with_retry(config=Mock())
        embed.assert_not_called()

    def test_skips_when_storage_cannot_be_read(self) -> None:
        """저장소를 못 읽으면 실패로 처리하지 않고 건너뛴다."""
        with (
            patch.object(model_warmup, "registered_document_count", return_value=None),
            patch.object(model_warmup.search_models, "rerank") as rerank,
        ):
            model_warmup.warm_models_with_retry(config=Mock())
        rerank.assert_not_called()

    def test_retries_loading_until_models_are_read(self) -> None:
        """로딩 실패 뒤 일정 간격으로 재시도해 두 모델을 모두 읽는다."""
        with (
            patch.object(model_warmup, "registered_document_count", return_value=3),
            patch.object(model_warmup.time, "sleep") as sleep,
            patch.object(model_warmup.search_models, "embed", side_effect=[RuntimeError("boom"), None]),
            patch.object(model_warmup.search_models, "rerank") as rerank,
        ):
            model_warmup.warm_models_with_retry(config=Mock())
        self.assertEqual(sleep.call_count, 1)
        rerank.assert_called_once()

    def test_gives_up_after_max_attempts(self) -> None:
        """최대 시도를 넘기면 포기하고 첫 질문에서 모델을 읽도록 둔다."""
        with (
            patch.object(model_warmup, "registered_document_count", return_value=3),
            patch.object(model_warmup, "WARMUP_MAX_ATTEMPTS", 2),
            patch.object(model_warmup.time, "sleep"),
            patch.object(model_warmup.search_models, "embed", side_effect=RuntimeError("boom")) as embed,
        ):
            model_warmup.warm_models_with_retry(config=Mock())
            self.assertEqual(embed.call_count, 2)
