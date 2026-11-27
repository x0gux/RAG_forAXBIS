"""실제 Office를 실행하지 않고 보호 문서 선택과 내보내기 연결·실패 기록을 검증한다."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"DATABASE_PASSWORD": "offline-office-key"}),
):
    from app.core.config import Settings
    from scripts import export_office_documents as exporter


class OfficeExportTests(unittest.TestCase):
    """정확한 보호 헤더와 제외 규칙을 확인하고 평문·실패 결과를 구분한다."""

    def setUp(self) -> None:
        """임시 원본 폴더와 PDF 연결을 준비하고 Office 프로세스 호출을 대체한다."""
        self.temporary = tempfile.TemporaryDirectory(prefix="llmrag-office-test-")
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.source = self.directory / "source"
        self.source.mkdir()
        self.mapping_path = self.directory / "exports.json"
        self.mapping_path.write_text(json.dumps({"manual.pdf": "existing-pdf.md"}), encoding="utf-8")
        self.config = Settings(
            _env_file=None, document_source_directory=str(self.source),
            document_exports_manifest=str(self.mapping_path), document_excluded_directories=["library"],
            office_powershell_executable=str(self.directory / "test-powershell.exe"),
            document_export_timeout_seconds=15,
        )
        self.run = self.enterContext(patch.object(exporter.subprocess, "run"))

    def test_only_protected_nonpdf_is_exported_and_pdf_mapping_is_preserved(self) -> None:
        """보호 XLSX만 작업자에 전달하고 평문·PDF·제외 폴더는 Office로 열지 않는다."""
        (self.source / "serial.xlsx").write_bytes(b"BMS DocuRay\x03protected workbook")
        (self.source / "plain.md").write_text("Plain document.", encoding="utf-8")
        (self.source / "prefix.txt").write_bytes(b"BMS other format")
        (self.source / "manual.pdf").write_bytes(b"BMS DocuRay protected PDF")
        (self.source / "library").mkdir()
        (self.source / "library" / "excluded.txt").write_bytes(b"BMS DocuRay excluded")

        def complete(arguments: list[str], **kwargs: object) -> subprocess.CompletedProcess:
            """실제 전달된 요청과 숨김 실행 인자를 확인한 뒤 시트 본문을 반환한다."""
            requests = json.loads(Path(arguments[-1]).read_text(encoding="utf-8-sig"))
            self.assertEqual([request["source_path"] for request in requests], ["serial.xlsx"])
            self.assertEqual(kwargs["timeout"], 15)
            self.assertEqual(kwargs["creationflags"], subprocess.CREATE_NO_WINDOW)
            results = [{
                "source_path": "serial.xlsx", "status": "exported", "markdown": "## Sheet1\n\n- A1: Robot-007\n",
                "error": None, "sheet_count": 1, "nonempty_cells": 1,
            }]
            return subprocess.CompletedProcess(arguments, 0, stdout=json.dumps(results), stderr="")

        self.run.side_effect = complete
        report = exporter.export_office_documents(config=self.config)
        self.assertEqual((report["plain_documents"], report["protected_documents"]), (2, 1))
        self.assertEqual((report["exported"], report["failed"]), (1, 0))
        mapping = json.loads(self.mapping_path.read_text(encoding="utf-8"))
        self.assertEqual(mapping["manual.pdf"], "existing-pdf.md")
        self.assertIn("Robot-007", Path(mapping["serial.xlsx"]).read_text(encoding="utf-8"))

    def test_protected_header_returned_as_content_is_reported_as_failure(self) -> None:
        """Office가 보호 헤더를 그대로 반환하면 연결을 추가하거나 성공으로 표시하지 않는다."""
        (self.source / "notes.txt").write_bytes(b"BMS DocuRay protected notes")
        result = [{
            "source_path": "notes.txt", "status": "exported", "markdown": "BMS DocuRay still encrypted",
            "error": None, "sheet_count": 0, "nonempty_cells": 0,
        }]
        self.run.return_value = subprocess.CompletedProcess([], 0, stdout=json.dumps(result), stderr="")
        report = exporter.export_office_documents(config=self.config)
        self.assertEqual((report["exported"], report["failed"]), (0, 1))
        self.assertEqual(json.loads(self.mapping_path.read_text(encoding="utf-8")), {"manual.pdf": "existing-pdf.md"})

    def test_worker_timeout_records_each_failed_document(self) -> None:
        """Office 대기 제한에 걸리면 요청 문서별 실패를 보고서에 남긴다."""
        (self.source / "notes.txt").write_bytes(b"BMS DocuRay protected notes")
        self.run.side_effect = subprocess.TimeoutExpired("offline-worker", 15)
        report = exporter.export_office_documents(config=self.config)
        self.assertEqual(report["failed"], 1)
        self.assertEqual(report["documents"][0]["source_path"], "notes.txt")
        self.assertIn("제한 시간", report["documents"][0]["error"])


if __name__ == "__main__":
    unittest.main()
