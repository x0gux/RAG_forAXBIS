"""외부 전송과 실제 모델 없이 OCR 원문·신뢰도·사설 문자 검출을 검증한다."""

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from pydantic import ValidationError

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"DATABASE_PASSWORD": "offline-ocr-key"}),
):
    from app.core.config import Settings
    from app.services import ManualInputError
    from app.services import document_ocr


class DocumentOcrTests(unittest.TestCase):
    """OCR 출력이 누락되거나 신뢰도가 낮은 경우에도 원문과 실패를 정확하게 구분한다."""

    def setUp(self) -> None:
        """임시 이미지 경로와 원격 호출 없는 OCR 엔진 대역을 준비한다."""
        temporary = tempfile.TemporaryDirectory(prefix="llmrag-ocr-test-")
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "page.png"
        self.path.write_bytes(b"offline image fixture")
        self.config = Settings(_env_file=None, document_ocr_min_confidence=0.7)
        self.engine = Mock()
        self.loader = self.enterContext(patch.object(document_ocr, "_load_engine", return_value=self.engine))
        self.box = [[10.0, 20.0], [110.0, 20.0], [110.0, 40.0], [10.0, 40.0]]

    def test_original_text_and_low_confidence_lines_are_preserved(self) -> None:
        """중국어 원문과 낮은 신뢰도 문구도 삭제·교정 없이 같은 순서로 반환한다."""
        self.engine.return_value = ([
            [self.box, "额定载荷 400kg", 0.98], [self.box, "待核对字段", 0.42],
        ], [0.1, 0.2, 0.3])
        page = document_ocr.ocr_image(self.path, config=self.config)
        self.assertEqual(page.markdown, "额定载荷 400kg\n\n待核对字段\n")
        self.assertEqual([line.confidence for line in page.lines], [0.98, 0.42])
        self.assertEqual(page.low_confidence_line_count, 1)
        self.assertEqual(page.lines[0].box, [tuple(point) for point in self.box])
        self.engine.assert_called_once_with(str(self.path.resolve()), text_score=0.0)

    def test_empty_recognition_is_an_explicit_failure(self) -> None:
        """빈 OCR 결과를 문서 변환 성공으로 표시하지 않는다."""
        self.engine.return_value = (None, None)
        with self.assertRaises(ManualInputError):
            document_ocr.ocr_image(self.path, config=self.config)

    def test_invalid_confidence_is_rejected_by_the_output_schema(self) -> None:
        """모델이 잘못된 신뢰도를 반환하면 검증 계층에서 거부한다."""
        self.engine.return_value = ([[self.box, "Detected text", float("nan")]], [0.1])
        with self.assertRaises(ValidationError):
            document_ocr.ocr_image(self.path, config=self.config)

    def test_private_use_characters_cover_all_unicode_planes(self) -> None:
        """일반 중국어와 구분하여 BMP·보충 평면의 사설 영역 문자를 센다."""
        self.assertEqual(document_ocr.private_use_character_count("正常 ABC \ue000 \U000f0000 \U00100000"), 3)
        self.assertEqual(document_ocr.private_use_character_count("额定载荷 400kg"), 0)


if __name__ == "__main__":
    unittest.main()
