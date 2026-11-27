"""문서 변환의 페이지 보존·최신 선택·압축 조사와 명시적인 실패를 검증한다."""

from io import BytesIO
import hashlib
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest
import zipfile

import openpyxl
import pymupdf

from app.services.document_conversion import convert_documents, document_identity, normalize_document_text


class DocumentConversionTests(unittest.TestCase):
    """실제 작은 문서와 압축 파일로 범용 변환 계약을 확인한다."""

    def test_latest_semantic_version_keeps_language_and_model(self) -> None:
        """압축 숫자 버전은 표지로 확인하고 서로 다른 언어와 모델 이름을 보존한다."""
        old = document_identity("Acme_Fleet_213_en.pdf", "Acme Fleet 2.13\nOperating instructions")
        latest = document_identity("Acme_Fleet_2.15_en_V2.pdf", "Acme Fleet 2.15")
        chinese = document_identity("Acme_Fleet_2.15_Cn.pdf", "Acme Fleet 2.15")
        model = document_identity("Robot_1500P_en.pdf", "Operating instructions")
        self.assertEqual(old[0], latest[0])
        self.assertLess(old[1], latest[1])
        self.assertNotEqual(chinese[0], latest[0])
        self.assertIn("1500p", model[0])
        self.assertNotEqual(document_identity("en/guide.md", "Setup procedure")[0], document_identity("ko/guide.md", "Setup procedure")[0])
        self.assertNotEqual(document_identity("Model-A/setup.md", "Setup procedure")[0], document_identity("Model-B/setup.md", "Setup procedure")[0])
        self.assertNotEqual(normalize_document_text("parameter_a: [1, 2]"), normalize_document_text("parametera: 12"))
        self.assertNotEqual(normalize_document_text("Set P1.0 to -5"), normalize_document_text("Set P10 to 5"))

    def test_all_pages_archives_duplicates_and_failures_are_reported(self) -> None:
        """모든 PDF 페이지·압축 문서를 읽고 이전판·중복·보호 파일을 구분한다."""
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "input"
            output = base / "markdown"
            source.mkdir()
            for version in ("2.9", "2.15"):
                with pymupdf.open() as document:
                    for number in range(2):
                        page = document.new_page()
                        page.insert_text((72, 72), f"Acme Fleet {version}\nPage {number + 1} procedure")
                    document.save(source / f"Acme_Fleet_{version}_en.pdf")
            (source / "protected.pdf").write_bytes(b"BMS DocuRay protected document")
            (source / "copy.md").write_text("# Shared\n\nKeep this procedure.\n", encoding="utf-8")
            with zipfile.ZipFile(source / "package.zip", "w") as archive:
                archive.writestr("docs/copy.txt", "Shared\nKeep this procedure.")
                archive.writestr("docs/extra.md", "# Additional\n\nArchive procedure.")
                archive.writestr("library/dependency.txt", "Third-party package information")
            manifest = convert_documents(source, output, excluded_directories={"library"})
            records = {item["source_path"]: item for item in manifest["documents"]}
            latest = records["Acme_Fleet_2.15_en.pdf"]
            self.assertEqual(latest["status"], "selected")
            self.assertEqual(latest["page_count"], 2)
            self.assertIn("<!-- page: 2 -->", (output / latest["markdown_path"]).read_text(encoding="utf-8"))
            self.assertEqual(records["Acme_Fleet_2.9_en.pdf"]["status"], "superseded")
            self.assertEqual(records["protected.pdf"]["status"], "failed")
            self.assertIn("표준 PDF", records["protected.pdf"]["reason"])
            self.assertEqual(len([item for item in records.values() if item["status"] == "duplicate"]), 1)
            self.assertEqual(records["package.zip!/docs/extra.md"]["status"], "selected")
            self.assertNotIn("package.zip!/library/dependency.txt", records)
            self.assertEqual(json.loads((output / "manifest.json").read_text(encoding="utf-8")), manifest)

    def test_specifications_do_not_become_document_versions(self) -> None:
        """임의 사양 숫자는 버전으로 추측하지 않고 표지·명시 라벨·파일 날짜만 사용한다."""
        family, version = document_identity("Files/product_catalog.pdf", "Product catalog\nUSB 3.0\nSpeed 0.5 m/s")
        self.assertEqual(version, ())
        family, version = document_identity("Files/catalog2026.04.pdf", "USB 3.0\nSpeed 0.5 m/s")
        self.assertEqual(version, (2026, 4))
        self.assertNotIn("2026", family)
        family, version = document_identity("Files/Acme_Fleet_213_en.pdf", "Acme.AMR\nUSB 3.0\nAcme Fleet 2.13\nSpeed 0.5 m/s")
        self.assertEqual(version, (2, 13))
        self.assertNotIn("213", family)
        self.assertEqual(document_identity("manual.pdf", "Document version: 4.2\nUSB 3.0")[1], (4, 2))
        apache = document_identity("licenses/PackageA/LICENSE.txt", "Version 2.0\nApache license")
        gnu = document_identity("licenses/PackageB/LICENSE.txt", "Version 3.0\nGNU license")
        self.assertNotEqual(apache[0], gnu[0])

    def test_duplicate_normalization_preserves_case_words_units_and_code(self) -> None:
        """본문 표시는 정리하되 API 대소문자·단어·단위·코드 들여쓰기 차이는 유지한다."""
        equal_documents = (
            ("# Guide\n\nStart **the** robot.\nRead carefully.", "Guide\n\nStart the robot. Read carefully."),
            ("Stop  \nthen restart.", "Stop then restart."),
            ("<!-- page: 1 -->\n\nLicense terms\nwrap here.", "License terms wrap here."),
            ("Start**Robot** now.", "StartRobot now."),
        )
        for markdown, plain in equal_documents:
            with self.subTest(markdown=markdown):
                self.assertEqual(normalize_document_text(markdown), normalize_document_text(plain))
        distinct_documents = (
            ("StartRobot", "startRobot"), ("Set P1 0", "Set P10"),
            ("Wait 1 m s", "Wait 1 ms"), ("Area 2 m²", "Area 2 m2"),
            ("```python\nif ready:\n    run()\n```", "```python\nif ready:\nrun()\n```"),
            ("```python\nprint('a  b')\n```", "```python\nprint('a b')\n```"),
            ("`a  b`", "`a b`"),
            ("```html\n<!-- keep this literal -->\n```", "```html\n\n```"),
        )
        for first, second in distinct_documents:
            with self.subTest(first=first, second=second):
                self.assertNotEqual(normalize_document_text(first), normalize_document_text(second))
        self.assertEqual(normalize_document_text("<!-- page: 1 -->"), "")

    def test_different_formats_keep_distinct_content_and_exact_archive_copies(self) -> None:
        """같은 이름의 MD·TXT는 별개 본문을 보존하고 압축의 동일 경로 파일만 최신으로 정리한다."""
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "input"
            folder = source / "package" / "tools"
            folder.mkdir(parents=True)
            (folder / "readMe.md").write_text("# Steps\n\nPerform setup. Extra safety instruction.", encoding="utf-8")
            (folder / "README.txt").write_text("Steps\n\nPerform setup.", encoding="utf-8")
            with zipfile.ZipFile(source / "package.zip", "w") as archive:
                archive.writestr(zipfile.ZipInfo("tools/readMe.md", date_time=(2000, 1, 1, 0, 0, 0)), "# Steps\n\nPrevious setup procedure.")
                archive.writestr("other/tools/readMe.md", "# Different tool\n\nOther setup procedure.")
            manifest = convert_documents(source, base / "output")
            records = {item["source_path"]: item for item in manifest["documents"]}
            self.assertEqual(records["package/tools/readMe.md"]["status"], "selected")
            self.assertEqual(records["package/tools/README.txt"]["status"], "selected")
            self.assertNotEqual(records["package/tools/readMe.md"]["family_key"], records["package/tools/README.txt"]["family_key"])
            self.assertEqual(records["package.zip!/tools/readMe.md"]["status"], "superseded")
            self.assertEqual(records["package.zip!/other/tools/readMe.md"]["status"], "selected")

    def test_content_duplicate_of_latest_version_does_not_restore_old_version(self) -> None:
        """최신판이 다른 계열과 같은 본문이어도 이전판을 다시 선택하지 않는다."""
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "input"
            source.mkdir()
            (source / "operations_1.0.md").write_text("Previous procedure", encoding="utf-8")
            (source / "operations_2.0.md").write_text("Current procedure", encoding="utf-8")
            (source / "another_document.md").write_text("Current procedure", encoding="utf-8")
            manifest = convert_documents(source, base / "output")
            records = {item["source_path"]: item for item in manifest["documents"]}
            self.assertEqual(records["operations_1.0.md"]["status"], "superseded")
            self.assertEqual(len([item for item in records.values() if item["status"] == "selected"]), 1)

    def test_spreadsheet_cells_and_streamed_tar_document(self) -> None:
        """모든 시트의 셀과 대형 배포 압축의 문서 후보를 별도 추출 없이 변환한다."""
        with TemporaryDirectory() as temporary:
            source = Path(temporary) / "input"
            source.mkdir()
            workbook = openpyxl.Workbook()
            workbook.active["A1"] = "Serial"
            workbook.active["B2"] = "Robot-123"
            workbook.create_sheet("Second")["A3"] = "Other model"
            workbook.save(source / "inventory.xlsx")
            data = b"# License guide\n\nInstall the license using the authorized tool.\n"
            with tarfile.open(source / "release.tgz", "w:gz") as archive:
                info = tarfile.TarInfo("docs/licensing.md")
                info.size = len(data)
                archive.addfile(info, BytesIO(data))
            output = Path(temporary) / "markdown"
            manifest = convert_documents(source, output)
            records = {item["source_path"]: item for item in manifest["documents"]}
            markdown = (output / records["inventory.xlsx"]["markdown_path"]).read_text(encoding="utf-8")
            self.assertIn("B2: Robot-123", markdown)
            self.assertIn("## Second", markdown)
            self.assertIn("A3: Other model", markdown)
            self.assertEqual(records["release.tgz!/docs/licensing.md"]["status"], "selected")

    def test_authorized_application_export_keeps_original_provenance(self) -> None:
        """보호 원본 대신 앱에서 내보낸 Markdown을 읽되 원본 경로와 해시를 보존한다."""
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "input"
            source.mkdir()
            (source / "protected.pdf").write_bytes(b"protected")
            export = base / "readable.md"
            export.write_text("<!-- page: 1 -->\n\nAuthorized original text.", encoding="utf-8")
            manifest = convert_documents(source, base / "output", readable_overrides={"protected.pdf": str(export)})
            record = manifest["documents"][0]
            self.assertEqual(record["status"], "selected")
            self.assertEqual(record["source_path"], "protected.pdf")
            self.assertEqual(record["page_count"], 1)
            self.assertEqual(record["readable_export"], str(export))

    def test_rerun_removes_the_previous_managed_markdown(self) -> None:
        """같은 원본을 갱신하면 관리 기록에 있던 이전 변환 파일만 정리한다."""
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "input"
            source.mkdir()
            original = source / "instructions.md"
            original.write_text("Previous procedure.", encoding="utf-8")
            output = base / "output"
            first = convert_documents(source, output)
            first_file = output / first["documents"][0]["markdown_path"]
            unmanaged = output / "personal.md"
            unmanaged.write_text("Personal notes", encoding="utf-8")
            original.write_text("Updated procedure.", encoding="utf-8")
            second = convert_documents(source, output)
            self.assertFalse(first_file.exists())
            self.assertTrue((output / second["documents"][0]["markdown_path"]).exists())
            self.assertTrue(unmanaged.exists())

    def test_pdf_symbol_bullets_are_restored_and_unmapped_glyphs_fail(self) -> None:
        """PDF 글머리표를 읽을 수 있게 복원하고 미해독 글꼴 문자를 성공 처리하지 않는다."""
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "input"
            source.mkdir()
            (source / "bullets.pdf").write_bytes(b"protected")
            (source / "glyphs.pdf").write_bytes(b"protected")
            bullets = base / "bullets.md"
            bullets.write_text("\uf0b7 Safe operation\n\uf02d Stop before maintenance.", encoding="utf-8")
            glyphs = base / "glyphs.md"
            glyphs.write_text("Unreadable parameter: \U00100044", encoding="utf-8")
            manifest = convert_documents(source, base / "markdown", readable_overrides={
                "bullets.pdf": str(bullets), "glyphs.pdf": str(glyphs),
            })
            records = {record["source_path"]: record for record in manifest["documents"]}
            self.assertEqual(records["bullets.pdf"]["status"], "selected")
            markdown = (base / "markdown" / records["bullets.pdf"]["markdown_path"]).read_text(encoding="utf-8")
            self.assertIn("• Safe operation", markdown)
            self.assertIn("- Stop before maintenance.", markdown)
            self.assertEqual(records["glyphs.pdf"]["status"], "failed")
            self.assertIn("OCR", records["glyphs.pdf"]["reason"])

    def test_source_change_invalidates_the_hashed_application_export(self) -> None:
        """원본이 바뀌면 같은 상대경로의 이전 앱 내보내기를 다시 등록하지 않는다."""
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "input"
            source.mkdir()
            original = source / "protected.pdf"
            original.write_bytes(b"previous protected document")
            export = base / f"{hashlib.sha256(original.read_bytes()).hexdigest()}.md"
            export.write_text("Previous authorized content.", encoding="utf-8")
            original.write_bytes(b"updated protected document")
            manifest = convert_documents(source, base / "output", readable_overrides={"protected.pdf": str(export)})
            self.assertEqual(manifest["documents"][0]["status"], "failed")
            self.assertIn("원본이 변경", manifest["documents"][0]["reason"])


if __name__ == "__main__":
    unittest.main()
