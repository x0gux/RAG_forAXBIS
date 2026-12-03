"""권한이 있는 숨김 Word·Excel COM으로 보호된 비PDF 문서를 Markdown으로 내보낸다."""

import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter

from app.core.config import PROJECT_ROOT, Settings, settings

DOCURAY_PREFIX = b"BMS DocuRay"
OFFICE_DOCUMENT_EXTENSIONS = {".md", ".txt", ".xlsx", ".csv"}


class OfficeExportResult(BaseModel):
    """숨김 Office 작업자가 반환한 문서별 성공·실패와 본문을 검증한다."""

    model_config = ConfigDict(extra="forbid")

    source_path: str
    status: Literal["exported", "failed"]
    markdown: str | None
    error: str | None
    sheet_count: int
    nonempty_cells: int


def export_office_documents(*, config: Settings = settings) -> dict[str, object]:
    """보호 헤더가 있는 비PDF만 Office에서 읽고 기존 PDF 내보내기 연결을 보존하여 병합한다."""
    source_root = Path(config.document_source_directory)
    manifest_path = Path(config.document_exports_manifest)
    exports_root = manifest_path.parent / "application_exports"
    exports_root.mkdir(parents=True, exist_ok=True)
    excluded = {name.casefold() for name in config.document_excluded_directories}
    requests = []
    plain_count = 0
    for path in sorted(source_root.rglob("*")):
        if path.is_file() and path.suffix.casefold() in OFFICE_DOCUMENT_EXTENSIONS:
            relative = path.relative_to(source_root)
            if not any(part.casefold() in excluded for part in relative.parts[:-1]):
                original = path.read_bytes()
                if original.startswith(DOCURAY_PREFIX):
                    requests.append({
                        "source_path": relative.as_posix(), "absolute_path": str(path.resolve()),
                        "extension": path.suffix.casefold(), "source_hash": hashlib.sha256(original).hexdigest(),
                    })
                else:
                    plain_count += 1
    mapping = TypeAdapter(dict[str, str]).validate_json(manifest_path.read_bytes()) if manifest_path.exists() else {}
    report: dict[str, object] = {"plain_documents": plain_count, "protected_documents": len(requests), "documents": []}
    results = []
    if requests:
        with TemporaryDirectory(prefix="llmrag-office-export-") as temporary:
            directory = Path(temporary)
            request_path = directory / "requests.json"
            request_path.write_text(json.dumps(requests, ensure_ascii=False), encoding="utf-8-sig")
            worker_path = directory / "export.ps1"
            worker_path.write_text(
                (PROJECT_ROOT / "scripts/export_office_documents.ps1").read_text(encoding="utf-8"),
                encoding="utf-8-sig",
            )
            startup = subprocess.STARTUPINFO()
            startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup.wShowWindow = subprocess.SW_HIDE
            worker_error = None
            try:
                completed = subprocess.run(
                    [
                        config.office_powershell_executable, "-NoProfile", "-NonInteractive",
                        "-ExecutionPolicy", "Bypass", "-File", str(worker_path), str(request_path),
                    ],
                    check=True, capture_output=True, text=True, encoding="utf-8-sig",
                    timeout=config.document_export_timeout_seconds,
                    startupinfo=startup, creationflags=subprocess.CREATE_NO_WINDOW,
                )
                results = TypeAdapter(list[OfficeExportResult]).validate_json(completed.stdout)
            except subprocess.TimeoutExpired:
                worker_error = "숨김 Office 내보내기가 설정된 제한 시간 안에 끝나지 않았습니다."
            except subprocess.CalledProcessError as error:
                worker_error = f"숨김 Office 작업 실행에 실패했습니다: {error.stderr.strip()}"
            if worker_error is not None:
                results = [
                    OfficeExportResult(
                        source_path=request["source_path"], status="failed", markdown=None,
                        error=worker_error, sheet_count=0, nonempty_cells=0,
                    )
                    for request in requests
                ]
        requested_paths = {request["source_path"] for request in requests}
        if {result.source_path for result in results} != requested_paths or len(results) != len(requests):
            raise RuntimeError("Office 내보내기 결과가 요청한 보호 문서 목록과 일치하지 않습니다.")
    hashes = {request["source_path"]: request["source_hash"] for request in requests}
    for result in results:
        record = result.model_dump(exclude={"markdown"})
        if result.status == "exported":
            markdown = (result.markdown or "").replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"
            if not markdown.strip() or markdown.lstrip().startswith(DOCURAY_PREFIX.decode()) or "\x00" in markdown:
                record.update({"status": "failed", "error": "Office가 읽을 수 있는 문서 본문을 반환하지 않았습니다."})
            else:
                output = exports_root / f"{hashes[result.source_path]}.md"
                output.write_text(markdown, encoding="utf-8", newline="\n")
                if output.read_bytes().startswith(DOCURAY_PREFIX):
                    record.update({"status": "failed", "error": "내보낸 Markdown이 다시 보호되어 평문 보관을 확인하지 못했습니다."})
                else:
                    mapping[result.source_path] = str(output.resolve())
                    record["markdown_path"] = str(output.resolve())
        report["documents"].append(record)
    report["exported"] = sum(record["status"] == "exported" for record in report["documents"])
    report["failed"] = sum(record["status"] == "failed" for record in report["documents"])
    manifest_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    (exports_root / "office_export_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    outcome = export_office_documents()
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    if outcome["failed"]:
        raise SystemExit("일부 보호 문서를 내보내지 못했습니다. Office 내보내기 보고서를 확인해 주세요.")
