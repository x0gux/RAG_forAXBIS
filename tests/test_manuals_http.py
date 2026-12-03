"""등록 목록·데이터 폴더 목록·폴더 파일 등록의 HTTP 계약을 검증한다."""

import os
import unittest
from datetime import datetime, timezone
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "sk-offline-manuals-http-key"}),
):
    from app.core.config import settings
    from app.main import app
    from app.schemas import (
        ManualCreateResponse,
        ManualMetadata,
        ManualSource,
        ManualSummary,
    )
    from app.services import ManualConflictError, ManualInputError, manuals


class ManualsHTTPTests(unittest.TestCase):
    """매뉴얼 목록·소스 목록·소스 등록 엔드포인트가 저장 서비스의 계약을 노출하는지 확인한다."""

    def setUp(self) -> None:
        """매뉴얼 서비스를 격리한 클라이언트를 준비한다."""
        self.base = settings.api_prefix
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.summary = ManualSummary(
            manual_id=uuid4(), title="Offline manual", source_filename="offline.md",
            created_at=datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
        )
        self.listed = self.enterContext(patch.object(
            manuals, "list_registered_manuals", return_value=[self.summary],
        ))
        self.sources = self.enterContext(patch.object(
            manuals, "list_markdown_sources",
            return_value=[ManualSource(filename="registered.md", size_bytes=10, registered=True)],
        ))
        self.imported = self.enterContext(patch.object(
            manuals, "import_markdown_source",
            return_value=ManualCreateResponse(
                manual_id=uuid4(), page_count=0, chunk_count=3,
                source_path="offline/source.md", jsonl_path="offline/chunks.jsonl",
                metadata=ManualMetadata(),
            ),
        ))

    def test_document_list_returns_summaries(self) -> None:
        """등록 목록 엔드포인트가 저장 서비스의 요약을 그대로 반환한다."""
        response = self.client.get(self.base + "/manuals/documents")
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()["manuals"]
        self.assertEqual(len(body), 1)
        self.assertEqual(body[0]["title"], "Offline manual")
        self.assertEqual(body[0]["created_at"], "2026-01-02T03:04:05Z")

    def test_source_list_returns_registered_flags(self) -> None:
        """소스 목록 엔드포인트가 파일 이름과 등록 여부를 반환한다."""
        response = self.client.get(self.base + "/manuals/sources")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["sources"], [{
            "filename": "registered.md", "size_bytes": 10, "registered": True,
        }])

    def test_source_import_registers_without_reupload(self) -> None:
        """폴더 파일 등록이 파일 이름으로 저장 서비스를 호출하고 201을 반환한다."""
        response = self.client.post(self.base + "/manuals/import", json={"filename": "offline.md"})
        self.assertEqual(response.status_code, 201, response.text)
        self.assertEqual(self.imported.call_args.args[0], "offline.md")
        self.assertEqual(response.json()["chunk_count"], 3)

    def test_source_import_normalizes_paths_and_rejects_missing_files(self) -> None:
        """경로 구분자는 제거해 폴더 밖을 보지 않고, 없는 파일은 오류로 안내한다."""
        response = self.client.post(self.base + "/manuals/import", json={"filename": "../offline.md"})
        self.assertEqual(response.status_code, 201, response.text)
        self.assertEqual(self.imported.call_args.args[0], "offline.md")
        response = self.client.post(self.base + "/manuals/import", json={"filename": "notes.txt"})
        self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self.imported.call_count, 1)
        self.imported.side_effect = ManualInputError("데이터 폴더에서 해당 파일을 찾을 수 없습니다. 목록을 새로고침해 주세요.")
        response = self.client.post(self.base + "/manuals/import", json={"filename": "offline.md"})
        self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(response.json()["detail"]["code"], "invalid_markdown")

    def test_duplicate_source_import_returns_conflict(self) -> None:
        """같은 원문의 재등록 시도를 409로 알리고 다시 색인하지 않는다."""
        self.imported.side_effect = ManualConflictError("같은 Markdown 원문이 이미 등록되어 있습니다.")
        response = self.client.post(self.base + "/manuals/import", json={"filename": "offline.md"})
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json()["detail"]["code"], "manual_already_exists")

    def test_pdf_upload_converts_and_registers(self) -> None:
        """PDF 업로드는 페이지 출처를 남긴 Markdown으로 변환되어 등록 절차로 전달된다."""
        import pymupdf

        document = pymupdf.open()
        page = document.new_page()
        page.insert_text((72, 72), "KMP 600P manual text")
        raw = document.tobytes()
        response_body = ManualCreateResponse(
            manual_id=uuid4(), page_count=1, chunk_count=1,
            source_path="x/source.md", jsonl_path="x/chunks.jsonl", metadata=ManualMetadata(),
        )
        with patch.object(manuals, "register_manual", return_value=response_body) as register:
            result = self.client.post(
                self.base + "/manuals", files={"file": ("kmp600p.pdf", raw, "application/pdf")},
            )
        self.assertEqual(result.status_code, 201, result.text)
        payload = register.call_args.args[0]
        self.assertEqual(payload.title, "kmp600p")
        self.assertIn("<!-- page: 1 -->", payload.markdown)
        self.assertIn("KMP 600P manual text", payload.markdown)

    def test_encrypted_pdf_upload_is_rejected_with_guidance(self) -> None:
        """암호 PDF는 변환에 실패하며 422 안내로 거부된다."""
        import pymupdf

        document = pymupdf.open()
        document.new_page()
        raw = document.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="secret", user_pw="secret")
        result = self.client.post(
            self.base + "/manuals", files={"file": ("locked.pdf", raw, "application/pdf")},
        )
        self.assertEqual(result.status_code, 422, result.text)
        self.assertIn("암호", result.json()["detail"]["message"])

    def test_textless_pdf_upload_is_rejected_with_guidance(self) -> None:
        """텍스트가 없는 PDF는 422 안내로 거부된다."""
        import pymupdf

        document = pymupdf.open()
        document.new_page()
        raw = document.tobytes()
        result = self.client.post(
            self.base + "/manuals", files={"file": ("scan.pdf", raw, "application/pdf")},
        )
        self.assertEqual(result.status_code, 422, result.text)
        self.assertIn("OCR", result.json()["detail"]["message"])


if __name__ == "__main__":
    unittest.main()
