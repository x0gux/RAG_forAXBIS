"""폴더 가져오기 CLI의 준비 순서·부분 실패·등록 전용 실행을 검증한다."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import NAMESPACE_URL, uuid5

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"DATABASE_PASSWORD": "offline-import-test-key"}),
):
    from app.core.config import Settings
    from app.services.bulk_manuals import PreparedManual
    from scripts import import_documents


class DocumentImportCommandTests(unittest.TestCase):
    """실제 임시 파일과 외부 저장소 모의 객체로 CLI의 작업 경계를 확인한다."""

    def setUp(self) -> None:
        """두 Markdown과 독립적인 출력 설정·변환 기록을 준비한다."""
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.markdown_root = base / "markdown"
        self.markdown_root.mkdir()
        self.jsonl_root = base / "jsonl"
        self.config = Settings(
            _env_file=None, document_source_directory=str(base / "source"),
            document_markdown_directory=str(self.markdown_root),
            document_jsonl_directory=str(self.jsonl_root),
            document_exports_manifest=str(base / "exports.json"),
        )
        self.manifest = {"source_root": str(base / "source"), "documents": [], "inventory": [], "summary": {"selected": 2}}
        for name in ("first", "second"):
            (self.markdown_root / f"{name}.md").write_text(f"Procedure {name}", encoding="utf-8")
            self.manifest["documents"].append({
                "source_path": f"{name}.pdf", "markdown_path": f"{name}.md",
                "title": name, "family_key": name, "status": "selected",
            })
        self.events: list[str] = []

    def prepare(self, markdown_path: Path, jsonl_path: Path, **options: object) -> PreparedManual:
        """준비 순서를 기록하고 토크나이저 없이 검증 가능한 JSONL 정보를 만든다."""
        self.events.append(markdown_path.stem)
        jsonl_path.parent.mkdir(parents=True, exist_ok=True)
        jsonl_path.write_text("{}\n", encoding="utf-8")
        return PreparedManual(
            manual_id=uuid5(NAMESPACE_URL, markdown_path.name), title=markdown_path.stem,
            filename=markdown_path.name, markdown_path=markdown_path, jsonl_path=jsonl_path,
            document_hash="a" * 64, jsonl_hash="b" * 64, chunk_count=1,
        )

    def register(self, prepared: list[PreparedManual], **options: object) -> dict[str, object]:
        """DB 호출 시 모든 문서의 JSONL이 이미 존재하는지 확인한다."""
        self.assertEqual(self.events, ["first", "second"])
        self.assertTrue(all(manual.jsonl_path.exists() for manual in prepared))
        self.events.append("database")
        return {"registered": 2, "skipped": 0, "replaced": 0}

    def test_all_jsonl_files_precede_the_database_transaction(self) -> None:
        """문서별 준비를 모두 마친 다음에만 일괄 DB 등록을 호출한다."""
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents", return_value=self.manifest),
            patch.object(import_documents, "prepare_manual", side_effect=self.prepare),
            patch.object(import_documents, "import_prepared_manuals", side_effect=self.register),
            patch("sys.argv", ["import_documents"]),
        ):
            import_documents.main()
        self.assertEqual(self.events, ["first", "second", "database"])

    def test_conversion_failures_preserve_prepared_files_and_block_registration(self) -> None:
        """실패 사유와 준비된 JSONL을 남기며 부분 등록을 자동 승인하지 않는다."""
        self.manifest["inventory"].append({"source_path": "protected.pdf", "status": "failed", "reason": "보호 문서"})
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents", return_value=self.manifest),
            patch.object(import_documents, "prepare_manual", side_effect=self.prepare),
            patch.object(import_documents, "import_prepared_manuals") as database,
            patch("sys.argv", ["import_documents"]),
        ):
            with self.assertRaises(SystemExit):
                import_documents.main()
        database.assert_not_called()
        report = json.loads((self.jsonl_root / "import_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "failed")
        self.assertEqual(len(report["prepared"]), 2)
        self.assertEqual(report["failures"][0]["source_path"], "protected.pdf")

    def test_register_only_reuses_managed_markdown_without_conversion(self) -> None:
        """Markdown 관리 파일을 등록할 때 원본 폴더 변환을 다시 실행하지 않는다."""
        (self.markdown_root / "manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents") as conversion,
            patch.object(import_documents, "prepare_manual", side_effect=self.prepare),
            patch.object(import_documents, "import_prepared_manuals", side_effect=self.register),
            patch("sys.argv", ["import_documents", "--register-only"]),
        ):
            import_documents.main()
        conversion.assert_not_called()

    def test_convert_only_never_calls_the_database(self) -> None:
        """변환 전용 실행은 JSONL을 준비하고 DB 연결을 생략한다."""
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents", return_value=self.manifest),
            patch.object(import_documents, "prepare_manual", side_effect=self.prepare),
            patch.object(import_documents, "import_prepared_manuals") as database,
            patch("sys.argv", ["import_documents", "--convert-only"]),
        ):
            import_documents.main()
        database.assert_not_called()
        report = json.loads((self.jsonl_root / "import_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "prepared")

    def test_success_removes_only_previous_managed_jsonl(self) -> None:
        """변환을 모두 마친 뒤 이전 기록의 JSONL만 지우고 개인 파일과 현재 파일을 유지한다."""
        self.jsonl_root.mkdir()
        stale = self.jsonl_root / "previous-owned.jsonl"
        stale.write_text("Previous generated chunks.", encoding="utf-8")
        personal = self.jsonl_root / "personal.jsonl"
        personal.write_text("Personal records.", encoding="utf-8")
        (self.jsonl_root / "import_report.json").write_text(
            json.dumps({"prepared": [{"jsonl_path": str(stale)}]}), encoding="utf-8",
        )
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents", return_value=self.manifest),
            patch.object(import_documents, "prepare_manual", side_effect=self.prepare),
            patch.object(import_documents, "import_prepared_manuals") as database,
            patch("sys.argv", ["import_documents", "--convert-only"]),
        ):
            import_documents.main()
        database.assert_not_called()
        self.assertFalse(stale.exists())
        self.assertTrue(personal.exists())
        self.assertTrue((self.jsonl_root / "first.jsonl").exists())

    def test_failed_run_keeps_previous_ownership_for_a_later_success(self) -> None:
        """등록에 실패하면 이전 파일과 소유 기록을 남기고 다음 성공에서 정리한다."""
        self.jsonl_root.mkdir()
        stale = self.jsonl_root / "previous-owned.jsonl"
        stale.write_text("Previous chunks.", encoding="utf-8")
        (self.jsonl_root / "import_report.json").write_text(
            json.dumps({"prepared": [{"jsonl_path": str(stale)}]}), encoding="utf-8",
        )
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents", return_value=self.manifest),
            patch.object(import_documents, "prepare_manual", side_effect=self.prepare),
            patch.object(import_documents, "import_prepared_manuals", side_effect=ValueError("Offline registration failed")),
            patch("sys.argv", ["import_documents"]),
        ):
            with self.assertRaises(SystemExit):
                import_documents.main()
        self.assertTrue(stale.exists())
        failed_report = json.loads((self.jsonl_root / "import_report.json").read_text(encoding="utf-8"))
        self.assertIn(str(stale.resolve()), failed_report["managed_jsonl_paths"])
        self.events.clear()
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents", return_value=self.manifest),
            patch.object(import_documents, "prepare_manual", side_effect=self.prepare),
            patch.object(import_documents, "import_prepared_manuals", side_effect=self.register),
            patch("sys.argv", ["import_documents"]),
        ):
            import_documents.main()
        self.assertFalse(stale.exists())

    def test_previous_path_outside_jsonl_directory_is_never_deleted(self) -> None:
        """변조되거나 이동된 기록이 관리 폴더 밖의 파일을 가리키면 작업 전에 거부한다."""
        self.jsonl_root.mkdir()
        outside = self.markdown_root / "personal.jsonl"
        outside.write_text("Personal records.", encoding="utf-8")
        (self.jsonl_root / "import_report.json").write_text(
            json.dumps({"prepared": [{"jsonl_path": str(outside)}]}), encoding="utf-8",
        )
        with (
            patch.object(import_documents, "settings", self.config),
            patch.object(import_documents, "convert_documents") as conversion,
            patch.object(import_documents, "import_prepared_manuals") as database,
            patch("sys.argv", ["import_documents", "--convert-only"]),
        ):
            with self.assertRaises(SystemExit):
                import_documents.main()
        conversion.assert_not_called()
        database.assert_not_called()
        self.assertTrue(outside.exists())


if __name__ == "__main__":
    unittest.main()
