"""로컬 OCR 모델로 문서 이미지의 원문·좌표·신뢰도를 보존하여 읽는다."""

import unicodedata
from functools import lru_cache
from pathlib import Path
from threading import Lock
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.core.config import Settings, settings
from app.services import ManualInputError

_inference_lock = Lock()


class OcrLine(BaseModel):
    """인식한 한 줄의 원문과 이미지 안 사각형 좌표·신뢰도를 검증한다."""

    model_config = ConfigDict(extra="forbid")

    box: list[tuple[float, float]] = Field(min_length=4, max_length=4)
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    confidence: float = Field(ge=0, le=1, allow_nan_inf=False)


class OcrPage(BaseModel):
    """이미지 한 장의 OCR 원문과 검토가 필요한 줄 수를 함께 반환한다."""

    model_config = ConfigDict(extra="forbid")

    image_path: str
    markdown: str
    lines: list[OcrLine] = Field(min_length=1)
    low_confidence_line_count: int = Field(ge=0)


@lru_cache(maxsize=1)
def _load_engine(detection: str, classification: str, recognition: str, threads: int) -> Any:
    """설정한 로컬 모델만 지연 로드하고 같은 모델 조합의 CPU 엔진을 재사용한다."""
    from rapidocr_onnxruntime import RapidOCR

    for model in (detection, classification, recognition):
        if not Path(model).is_file():
            raise FileNotFoundError(f"OCR 모델 파일이 없습니다: {model}")
    return RapidOCR(
        det_model_path=detection, cls_model_path=classification, rec_model_path=recognition,
        intra_op_num_threads=threads, inter_op_num_threads=threads,
        det_use_cuda=False, cls_use_cuda=False, rec_use_cuda=False,
        det_use_dml=False, cls_use_dml=False, rec_use_dml=False,
        text_score=0.0,
    )


def private_use_character_count(text: str) -> int:
    """문자 매핑 손실 여부를 확인할 수 있도록 유니코드 사설 영역 문자의 수를 센다."""
    return sum(unicodedata.category(character) == "Co" for character in text)


def ocr_image(image_path: Path, *, config: Settings = settings) -> OcrPage:
    """이미지 전체의 인식 문구를 번역·추정·저신뢰 줄 삭제 없이 좌표와 함께 반환한다."""
    image_path = image_path.resolve(strict=True)
    with _inference_lock:
        engine = _load_engine(
            config.document_ocr_detection_model, config.document_ocr_classification_model,
            config.document_ocr_recognition_model, config.document_ocr_threads,
        )
        results, _ = engine(str(image_path), text_score=0.0)
    if not results:
        raise ManualInputError(f"이미지에서 인식할 수 있는 문자가 없습니다: {image_path}")
    lines = [OcrLine(box=box, text=text, confidence=confidence) for box, text, confidence in results]
    return OcrPage(
        image_path=str(image_path), markdown="\n\n".join(line.text for line in lines) + "\n",
        lines=lines,
        low_confidence_line_count=sum(line.confidence < config.document_ocr_min_confidence for line in lines),
    )
