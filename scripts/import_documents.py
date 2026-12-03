"""설정한 문서 폴더를 Markdown·JSONL로 먼저 준비한 뒤 현재 문서만 일괄 등록한다."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path

from pydantic import TypeAdapter

from app.core.config import PROJECT_ROOT, settings
from app.services import ManualInputError, ManualStorageError, PipelineNotImplementedError, SearchServiceError
from app.services.bulk_manuals import PreparedManual, import_prepared_manuals, prepare_manual
from app.services.document_conversion import convert_documents


def main() -> None:
    """변환·JSONL 작성·DB 등록을 순서대로 실행하고 일부 실패와 재실행 결과를 보고한다."""
    parser = argparse.ArgumentParser(description="폴더 문서 → Markdown → JSONL → PostgreSQL·Qdrant")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--convert-only", action="store_true", help="Markdown·JSONL까지만 준비하고 DB에는 등록하지 않음")
    modes.add_argument("--register-only", action="store_true", help="기존 manifest의 Markdown으로 JSONL을 다시 만들고 등록")
    parser.add_argument("--allow-partial", action="store_true", help="변환하지 못한 문서가 있어도 준비된 문서만 명시적으로 등록")
    parser.add_argument("--overrides", type=Path, help="권한 있는 앱에서 내보낸 원본 경로 → Markdown 경로 JSON 매핑")
    args = parser.parse_args()
    markdown_root = Path(settings.document_markdown_directory)
    jsonl_root = Path(settings.document_jsonl_directory)
    jsonl_root.mkdir(parents=True, exist_ok=True)
    report_path = jsonl_root / "import_report.json"
    prepared_reports: list[dict[str, object]] = []
    managed_jsonl_paths: set[Path] = set()
    report: dict[str, object] = {
        "started_at": datetime.now(timezone.utc).isoformat(), "status": "preparing",
        "markdown_directory": str(markdown_root), "jsonl_directory": str(jsonl_root),
        "allow_partial": args.allow_partial, "prepared": prepared_reports,
    }
    try:
        if report_path.exists():
            previous_report = json.loads(report_path.read_text(encoding="utf-8"))
            managed_jsonl_paths.update(Path(item["jsonl_path"]).resolve() for item in previous_report.get("prepared", []))
            managed_jsonl_paths.update(Path(path).resolve() for path in previous_report.get("managed_jsonl_paths", []))
            for path in managed_jsonl_paths:
                if not path.is_relative_to(jsonl_root.resolve()) or path.suffix.casefold() != ".jsonl":
                    raise ValueError("이전 등록 기록의 JSONL 경로가 관리 폴더 밖을 가리키거나 JSONL 파일이 아닙니다.")
        if args.register_only:
            manifest = json.loads((markdown_root / "manifest.json").read_text(encoding="utf-8"))
        else:
            overrides_path = args.overrides or Path(settings.document_exports_manifest)
            overrides = {}
            if args.overrides is not None or overrides_path.exists():
                values = TypeAdapter(dict[str, str]).validate_json(overrides_path.read_text(encoding="utf-8-sig"))
                for key, value in values.items():
                    path = Path(value)
                    overrides[key] = str(path if path.is_absolute() else PROJECT_ROOT / path)
            manifest = convert_documents(
                Path(settings.document_source_directory), markdown_root,
                excluded_directories=set(settings.document_excluded_directories),
                excluded_files=set(settings.document_excluded_files),
                readable_overrides=overrides,
            )
        selected = [record for record in manifest["documents"] if record["status"] == "selected"]
        failures = [record for record in manifest["inventory"] if record["status"] == "failed"]
        report.update({"conversion_summary": manifest["summary"], "failures": failures})
        print("문서 조사·변환: " + json.dumps(manifest["summary"], ensure_ascii=False), flush=True)
        if not selected:
            raise ManualInputError("변환된 Markdown 문서가 없습니다. manifest의 실패·제외 사유를 확인해 주세요.")
        prepared: list[PreparedManual] = []
        families: dict[str, str] = {}
        selected_ids: dict[str, str] = {}
        family_counts = Counter(record["family_key"] for record in selected)
        for index, record in enumerate(selected, start=1):
            markdown_path = markdown_root / record["markdown_path"]
            manual = prepare_manual(
                markdown_path, jsonl_root / markdown_path.with_suffix(".jsonl").name,
                title=record["title"], config=settings,
            )
            prepared.append(manual)
            selected_ids[record["source_path"]] = str(manual.manual_id)
            family = record["family_key"]
            # 같은 계열인지 확정하지 못해 보존한 문서는 출처를 붙여 별도 연결한다.
            families[str(manual.manual_id)] = family if family_counts[family] == 1 else f"{family}::{record['source_path']}"
            prepared_reports.append(manual.model_dump(mode="json"))
            print(f"JSONL 준비 {index}/{len(selected)}: {markdown_path.name} ({manual.chunk_count}개 청크)", flush=True)
        report["prepared_document_count"] = len(prepared)
        report["prepared_chunk_count"] = sum(manual.chunk_count for manual in prepared)
        if failures and not args.allow_partial:
            raise ManualInputError(
                f"문서 {len(failures)}개를 변환하지 못해 DB 등록을 보류했습니다. "
                "보호 문서를 앱에서 내보낸 뒤 다시 실행하거나 일부 등록에 --allow-partial을 명시해 주세요."
            )
        if args.convert_only:
            report["status"] = "prepared_partial" if failures else "prepared"
        else:
            aliases: dict[str, str] = {}
            documents_by_path = {record["source_path"]: record for record in manifest["documents"]}
            canonical_families = {family: manual_id for manual_id, family in families.items()}
            for record in manifest["documents"]:
                if record["status"] in {"selected", "duplicate", "superseded"}:
                    selected_record = record
                    while selected_record["status"] != "selected":
                        selected_record = documents_by_path[selected_record["selected_path"]]
                    manual_id = selected_ids[selected_record["source_path"]]
                    family = record["family_key"]
                    aliases[f"{family}::{record['source_path']}"] = manual_id
                    if family not in canonical_families or canonical_families[family] == manual_id:
                        aliases.setdefault(family, manual_id)
            report["database"] = import_prepared_manuals(
                prepared, source_root=manifest["source_root"], family_keys=families,
                family_aliases=aliases, config=settings,
            )
            report["status"] = "registered_partial" if failures else "registered"
        # 전체 준비·등록을 마친 뒤에만 이전 실행이 소유한 JSONL을 정리한다.
        current_jsonl_paths = {manual.jsonl_path.resolve() for manual in prepared}
        for path in managed_jsonl_paths - current_jsonl_paths:
            path.unlink(missing_ok=True)
        managed_jsonl_paths = current_jsonl_paths
        print("작업 결과: " + json.dumps({key: value for key, value in report.items() if key in {"status", "prepared_document_count", "prepared_chunk_count", "database"}}, ensure_ascii=False), flush=True)
    except (OSError, ValueError, ManualStorageError, PipelineNotImplementedError, SearchServiceError) as error:
        report.update({"status": "failed", "error": str(error)})
        raise SystemExit(f"문서 가져오기에 실패했습니다: {error}\n보고서: {report_path}") from None
    finally:
        # 실패한 실행에서도 이전 소유 기록을 남겨 다음 성공 시 누락 없이 정리한다.
        managed_jsonl_paths.update(Path(item["jsonl_path"]).resolve() for item in prepared_reports)
        report["managed_jsonl_paths"] = sorted(str(path) for path in managed_jsonl_paths)
        report["finished_at"] = datetime.now(timezone.utc).isoformat()
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"보고서: {report_path}")


if __name__ == "__main__":
    main()
