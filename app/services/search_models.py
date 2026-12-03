"""다운로드한 검색 모델을 로컬에서 한 번만 읽고 CPU 추론에 재사용한다."""

from threading import Lock
from typing import Any

from app.core.config import Settings, settings
from app.schemas import Source
from app.services import ManualInputError, PipelineNotImplementedError, SearchServiceError


class LocalSearchModels:
    """임베딩·재정렬 모델의 지연 로드와 동시 실행을 관리한다."""

    def __init__(self, config: Settings = settings) -> None:
        """실행 설정과 잠금만 준비하고 모델 로드는 첫 검색까지 미룬다."""
        self.config = config
        self._lock = Lock()
        self._embedding_tokenizer: Any = None
        self._embedding_model: Any = None
        self._reranker_tokenizer: Any = None
        self._reranker_model: Any = None

    def count_embedding_tokens(self, text: str) -> int:
        """모델 가중치 없이 로컬 토크나이저로 특수 토큰을 포함한 입력 길이를 계산한다."""
        with self._lock:
            try:
                from transformers import AutoTokenizer

                if self._embedding_tokenizer is None:
                    self._embedding_tokenizer = AutoTokenizer.from_pretrained(
                        self.config.embedding_model, local_files_only=True, trust_remote_code=False,
                    )
                count = len(self._embedding_tokenizer.encode(text, add_special_tokens=True))
            except ImportError:
                raise PipelineNotImplementedError(
                    "로컬 검색 모델 실행에 필요한 requirements-inference.txt의 패키지를 설치해 주세요."
                ) from None
            except MemoryError:
                raise SearchServiceError(
                    "모델 로딩에 필요한 메모리가 부족합니다. 다른 프로그램을 정리한 뒤 다시 시도해 주세요."
                ) from None
            except (OSError, RuntimeError, ValueError):
                raise SearchServiceError("로컬 임베딩 토크나이저를 읽거나 실행하지 못했습니다.") from None
        return count

    def embed(self, query: str, *, truncate: bool = True) -> list[float]:
        """단일 질문·문서를 공통 배치 추론으로 처리하여 CLS 검색 벡터를 반환한다."""
        return self.embed_many([query], truncate=truncate)[0]

    def embed_many(self, texts: list[str], *, truncate: bool = False) -> list[list[float]]:
        """본문을 설정한 배치 크기로 함께 추론하고 입력 순서대로 정규화한 CLS 벡터를 반환한다."""
        result: list[list[float]] = []
        for start in range(0, len(texts), self.config.manual_index_batch_size):
            batch = texts[start:start + self.config.manual_index_batch_size]
            with self._lock:
                try:
                    import torch
                    from transformers import AutoModel, AutoTokenizer

                    if self._embedding_tokenizer is None:
                        self._embedding_tokenizer = AutoTokenizer.from_pretrained(
                            self.config.embedding_model,
                            local_files_only=True,
                            trust_remote_code=False,
                        )
                    inputs = self._embedding_tokenizer(
                        batch,
                        padding=True,
                        truncation=truncate,
                        max_length=self.config.embedding_max_length if truncate else None,
                        return_tensors="pt",
                    )
                    if not truncate and inputs["input_ids"].shape[-1] > self.config.embedding_max_length:
                        raise ManualInputError("청크가 임베딩 토큰 한도를 초과했습니다. 문단이나 표의 한 행을 더 작게 나눠 주세요.")
                    if self._embedding_model is None:
                        model = AutoModel.from_pretrained(
                            self.config.embedding_model,
                            local_files_only=True,
                            trust_remote_code=False,
                        )
                        model.to(self.config.model_device)
                        model.eval()
                        self._embedding_model = model
                    inputs = {
                        name: tensor.to(self.config.model_device) for name, tensor in inputs.items()
                    }
                    with torch.inference_mode():
                        # 다운로드한 bge-m3의 pooling 설정은 각 입력의 첫 CLS 토큰을 사용한다.
                        hidden = self._embedding_model(**inputs).last_hidden_state[:, 0]
                        vectors = torch.nn.functional.normalize(hidden, p=2, dim=1).cpu().tolist()
                except ManualInputError:
                    raise
                except ImportError:
                    raise PipelineNotImplementedError(
                        "로컬 검색 모델 실행에 필요한 requirements-inference.txt의 패키지를 설치해 주세요."
                    ) from None
                except MemoryError:
                    raise SearchServiceError(
                        "모델 로딩에 필요한 메모리가 부족합니다. 다른 프로그램을 정리한 뒤 다시 시도해 주세요."
                    ) from None
                except (OSError, RuntimeError, ValueError):
                    raise SearchServiceError(
                        "로컬 임베딩 모델을 읽거나 실행하지 못했습니다. 모델 파일과 실행 설정을 확인해 주세요."
                    ) from None

                if len(vectors) != len(batch):
                    raise SearchServiceError("임베딩 벡터 개수가 입력 본문 개수와 일치하지 않습니다.")
                if any(len(vector) != self.config.qdrant_vector_size for vector in vectors):
                    raise SearchServiceError("임베딩 벡터 크기가 Qdrant 컬렉션 설정과 일치하지 않습니다.")
                result.extend(vectors)
        return result

    def rerank(self, query: str, sources: list[Source]) -> list[float]:
        """질문과 각 본문을 배치로 비교하고 입력 순서대로 관련도 점수를 반환한다."""
        scores: list[float] = []
        for start in range(0, len(sources), self.config.reranker_batch_size):
            # 대용량 모델의 중복 로드와 동시 추론으로 인한 메모리 증가를 방지한다.
            with self._lock:
                try:
                    import torch
                    from transformers import AutoModelForSequenceClassification, AutoTokenizer

                    if self._reranker_model is None:
                        tokenizer = AutoTokenizer.from_pretrained(
                            self.config.reranker_model,
                            local_files_only=True,
                            trust_remote_code=False,
                        )
                        model = AutoModelForSequenceClassification.from_pretrained(
                            self.config.reranker_model,
                            local_files_only=True,
                            trust_remote_code=False,
                        )
                        model.to(self.config.model_device)
                        model.eval()
                        self._reranker_tokenizer = tokenizer
                        self._reranker_model = model

                    batch = sources[start:start + self.config.reranker_batch_size]
                    inputs = self._reranker_tokenizer(
                        [(query, source.content) for source in batch],
                        padding=True,
                        truncation=True,
                        max_length=self.config.reranker_max_length,
                        return_tensors="pt",
                    )
                    inputs = {
                        name: tensor.to(self.config.model_device) for name, tensor in inputs.items()
                    }
                    with torch.inference_mode():
                        logits = self._reranker_model(**inputs).logits.view(-1).float()
                        scores.extend(logits.sigmoid().cpu().tolist())
                except ImportError:
                    raise PipelineNotImplementedError(
                        "로컬 검색 모델 실행에 필요한 requirements-inference.txt의 패키지를 설치해 주세요."
                    ) from None
                except MemoryError:
                    raise SearchServiceError(
                        "모델 로딩에 필요한 메모리가 부족합니다. 다른 프로그램을 정리한 뒤 다시 시도해 주세요."
                    ) from None
                except (OSError, RuntimeError, ValueError):
                    raise SearchServiceError(
                        "로컬 재정렬 모델을 읽거나 실행하지 못했습니다. 모델 파일과 실행 설정을 확인해 주세요."
                    ) from None

        if len(scores) != len(sources):
            raise SearchServiceError("재정렬 점수 개수가 검색 후보 개수와 일치하지 않습니다.")
        return scores


search_models = LocalSearchModels()
