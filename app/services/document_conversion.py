"""폴더와 압축 파일의 문서를 Markdown으로 변환하고 최신 원문만 선택한다."""

from collections import Counter
from datetime import datetime
import hashlib
from io import BytesIO
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import tarfile
from tempfile import TemporaryDirectory
from typing import Any
import unicodedata
import zipfile

from markdown_it import MarkdownIt
import openpyxl
import py7zr
import pymupdf


DOCUMENT_EXTENSIONS = {".pdf", ".md", ".txt", ".xlsx", ".csv"}
ARCHIVE_EXTENSIONS = {".zip", ".7z", ".tgz", ".tar", ".tar.gz"}
VERSION_PATTERN = re.compile(r"(?<![\d.])(\d{1,4}(?:\.\d{1,3}){1,3})(?![\d.])")
GENERIC_DOCUMENT_NAMES = {"readme", "history", "changelog", "version", "changes", "guide", "manual", "instructions"}
LANGUAGE_NAMES = {"en", "eng", "english", "cn", "zh", "chinese", "ko", "kr", "korean", "de", "german", "ja", "jp", "japanese", "fr", "french", "es", "spanish"}
DOCUMENT_CONTAINER_NAMES = {"", ".", "files", "docs", "documents", "manuals"}


def normalize_document_text(text: str) -> str:
    """Markdown 꾸밈과 문단 줄바꿈만 정리하고 대소문자·단어 경계·코드 원문은 보존한다."""
    parts: list[tuple[str, ...]] = []
    prose: list[str] = []
    inline_codes: list[str] = []
    for token in MarkdownIt("commonmark").enable("table").parse(text):
        if token.type == "inline":
            inline_parts = []
            for child in token.children:
                if child.type in {"text", "code_inline", "html_inline"}:
                    if child.type != "html_inline" or not re.fullmatch(r"<!--.*?-->", child.content, re.DOTALL):
                        inline_parts.append(child.content)
                    if child.type == "code_inline":
                        inline_codes.append(child.content)
                elif child.type in {"softbreak", "hardbreak"}:
                    inline_parts.append(" ")
            prose.append("".join(inline_parts))
        elif token.type in {"fence", "code_block"}:
            normalized_prose = re.sub(r"\s+", " ", unicodedata.normalize("NFC", "\n".join(prose))).strip()
            if normalized_prose:
                parts.append(("text", normalized_prose))
            prose = []
            parts.append(("code", token.info.strip(), token.content))
        elif token.type == "html_block" and not re.fullmatch(r"\s*<!--.*?-->\s*", token.content, re.DOTALL):
            prose.append(token.content)
    normalized_prose = re.sub(r"\s+", " ", unicodedata.normalize("NFC", "\n".join(prose))).strip()
    if normalized_prose:
        parts.append(("text", normalized_prose))
    # 인라인 코드의 문자열 안 공백도 값의 일부일 수 있으므로 별도로 원문을 비교한다.
    return json.dumps({"parts": parts, "inline_codes": inline_codes}, ensure_ascii=False, separators=(",", ":")) if parts else ""


def document_identity(filename: str, text: str) -> tuple[str, tuple[int, ...]]:
    """파일명과 앞부분에 명시된 버전만 제거하여 언어·모델을 보존한 문서 계열을 만든다."""
    path = PurePosixPath(filename.replace("\\", "/").replace("!", "/"))
    stem = unicodedata.normalize("NFKC", path.stem).casefold()
    filename_versions = list(VERSION_PATTERN.finditer(stem))
    title_words = [
        word for word in re.findall(r"[^\W_]+", stem)
        if word.isalpha() and word not in LANGUAGE_NAMES and word not in GENERIC_DOCUMENT_NAMES
    ]
    version_match = filename_versions[0] if filename_versions else None
    if version_match is None:
        front = unicodedata.normalize("NFKC", text[:3000]).casefold()
        labels = re.search(
            r"^\s*(?:#{1,6}\s*)?(?:(?:manual|document)\s+)?"
            r"(?:version|revision|rev|ver|edition|매뉴얼\s*버전|문서\s*버전|개정판|版本)"
            r"[\s:：=._-]*(?:v\s*)?(\d{1,4}(?:\.\d{1,3}){0,3})(?![\d.])",
            front, re.MULTILINE,
        )
        cover = None
        if title_words:
            title_pattern = r"[\W_]+".join(map(re.escape, title_words))
            cover = re.search(
                rf"(?<!\w){title_pattern}[\s._/-]*(?:(?:version|revision|rev|ver|v)[\s.:=_-]*)?"
                + VERSION_PATTERN.pattern,
                front,
            )
        declared = [match for match in (labels, cover) if match is not None]
        if declared:
            version_match = min(declared, key=lambda match: match.start())
    version = tuple(map(int, version_match.group(1).split("."))) if version_match else ()
    family = stem
    if version:
        explicit = version_match.group(1)
        family = re.sub(rf"(?<![\d.]){re.escape(explicit)}(?![\d.])", " ", family)
        # 숫자를 붙인 파일명은 실제 표지에서 같은 버전을 읽었을 때만 버전으로 해석한다.
        if not filename_versions:
            compact = "".join(map(str, version))
            family = re.sub(rf"(?<![a-z0-9]){compact}(?![a-z0-9])", " ", family)
    revision = re.search(r"(?:^|[\s_+.-])v(\d+)(?:$|[\s_+.-])", stem)
    if revision:
        version += (int(revision.group(1)),)
        family = re.sub(r"(?:^|[\s_+.-])v\d+(?=$|[\s_+.-])", " ", family)
    family = re.sub(r"[\W_]+", " ", family, flags=re.UNICODE).strip()
    filename_parts = set(family.split())
    path_languages = [part.casefold() for part in path.parts[:-1] if part.casefold() in LANGUAGE_NAMES]
    if path_languages and not filename_parts.intersection(LANGUAGE_NAMES):
        family += " " + path_languages[-1]
    if stem in GENERIC_DOCUMENT_NAMES or (
        path.parent.name.casefold() not in DOCUMENT_CONTAINER_NAMES
        and (not version or (not filename_versions and len(title_words) <= 1))
    ):
        parent = re.sub(r"[\W_]+", " ", path.parent.name.casefold()).strip()
        family = f"{parent} {family}"
    return family, version


def _decode_text(data: bytes) -> str:
    """문서의 BOM과 일반적인 다국어 인코딩을 읽고 해독 실패를 명시한다."""
    encodings = ("utf-16",) if data.startswith((b"\xff\xfe", b"\xfe\xff")) else ("utf-8-sig", "gb18030", "cp949")
    text = None
    for encoding in encodings:
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            pass
    if text is None or "\x00" in text:
        raise ValueError("지원하는 텍스트 인코딩으로 문서를 읽지 못했습니다.")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def pdf_markdown(data: bytes) -> tuple[str, int, list[int]]:
    """PDF의 모든 페이지에서 문단·표와 페이지 출처를 추출하고 빈 페이지를 기록한다."""
    if not data.lstrip().startswith(b"%PDF"):
        raise ValueError("표준 PDF가 아닙니다. 보호 문서는 권한이 있는 Adobe에서 PDF로 내보내야 합니다.")
    pages = []
    empty_pages = []
    with pymupdf.open(stream=data, filetype="pdf") as document:
        if document.needs_pass:
            raise ValueError("암호로 보호된 PDF입니다. 권한이 있는 앱에서 읽을 수 있는 PDF로 내보내 주세요.")
        for page_index, page in enumerate(document):
            tables = page.find_tables().tables
            table_rectangles = [pymupdf.Rect(table.bbox) for table in tables]
            items = []
            for block in page.get_text("blocks", sort=True):
                rectangle = pymupdf.Rect(block[:4])
                if block[6] == 0 and not any(rectangle in table_rectangle for table_rectangle in table_rectangles):
                    text = block[4].strip()
                    if text:
                        items.append((block[1], block[0], text))
            for table in tables:
                rows = table.extract()
                if rows:
                    cleaned = [[str(cell or "").replace("|", "\\|").replace("\n", "<br>") for cell in row] for row in rows]
                    width = max(map(len, cleaned))
                    cleaned = [row + [""] * (width - len(row)) for row in cleaned]
                    lines = ["| " + " | ".join(cleaned[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
                    lines.extend("| " + " | ".join(row) + " |" for row in cleaned[1:])
                    items.append((table.bbox[1], table.bbox[0], "\n".join(lines)))
            content = "\n\n".join(item[2] for item in sorted(items))
            if not content.strip():
                empty_pages.append(page_index + 1)
            pages.append(f"<!-- page: {page_index + 1} -->\n\n{content}")
        page_count = len(document)
    if len(empty_pages) == page_count:
        raise ValueError("PDF에서 텍스트를 추출하지 못했습니다. 이미지 문서는 OCR이 필요합니다.")
    return "\n\n".join(pages).strip() + "\n", page_count, empty_pages


def _spreadsheet_markdown(data: bytes) -> str:
    """통합 문서의 모든 시트와 셀을 수식 또는 값 그대로 Markdown 목록으로 변환한다."""
    if not data.startswith(b"PK"):
        raise ValueError("표준 XLSX가 아닙니다. 보호 문서는 권한이 있는 Excel에서 XLSX로 내보내야 합니다.")
    sections = []
    workbook = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=False)
    try:
        for sheet in workbook:
            lines = [f"## {sheet.title}", ""]
            for row in sheet.iter_rows():
                values = [f"{cell.coordinate}: {cell.value}" for cell in row if cell.value is not None]
                if values:
                    # 긴 설명 셀도 표의 행 한도에 묶이지 않도록 행별 목록으로 보존한다.
                    lines.append("- " + " ; ".join(values))
            sections.append("\n".join(lines))
    finally:
        workbook.close()
    return "\n\n".join(sections).strip() + "\n"


def convert_documents(
    source_root: Path, output_root: Path, *, excluded_directories: set[str] | None = None,
    excluded_files: set[str] | None = None, readable_overrides: dict[str, str] | None = None,
) -> dict[str, Any]:
    """전체 파일을 조사하고 압축 내부 문서까지 변환한 뒤 중복·이전판을 제외한 목록을 저장한다."""
    source_root = source_root.resolve(strict=True)
    output_root = output_root.resolve()
    excluded = {name.casefold() for name in (excluded_directories or set())}
    excluded_names = {name.casefold() for name in (excluded_files or set())}
    overrides = readable_overrides or {}
    output_root.mkdir(parents=True, exist_ok=True)
    previous_manifest = None
    if (output_root / "manifest.json").exists():
        previous_manifest = json.loads((output_root / "manifest.json").read_text(encoding="utf-8"))
    manifest: dict[str, Any] = {"source_root": str(source_root), "documents": [], "inventory": []}
    candidates: list[dict[str, Any]] = []

    def ingest(source_path: str, size: int, modified: float, data: bytes | None, *, reason: str = "") -> None:
        """하나의 파일을 분류하고 실제 본문이 있는 문서만 변환 후보로 기록한다."""
        suffix = PurePosixPath(source_path).suffix.casefold()
        inventory = {"source_path": source_path, "size": size, "status": "excluded", "reason": reason or "문서 형식이 아닌 프로그램·리소스 파일"}
        manifest["inventory"].append(inventory)
        if data is not None and suffix in DOCUMENT_EXTENSIONS:
            record: dict[str, Any] = {
                "source_path": source_path, "source_hash": hashlib.sha256(data).hexdigest(),
                "source_modified": modified, "page_count": 0, "empty_pages": [],
                "status": "failed", "reason": "", "markdown_path": None,
            }
            manifest["documents"].append(record)
            try:
                override = overrides.get(source_path) or overrides.get(str(source_root / source_path))
                if override is not None:
                    export_path = Path(override)
                    if re.fullmatch(r"[a-f0-9]{64}", export_path.stem) and export_path.stem != record["source_hash"]:
                        raise ValueError("앱에서 내보낸 뒤 원본이 변경되었습니다. 현재 원본을 다시 읽어 내보내 주세요.")
                    markdown = export_path.read_text(encoding="utf-8-sig")
                    record["readable_export"] = override
                    record["page_count"] = len(set(re.findall(r"<!--\s*page\s*:\s*(\d+)\s*-->", markdown, re.IGNORECASE)))
                elif suffix == ".pdf":
                    markdown, record["page_count"], record["empty_pages"] = pdf_markdown(data)
                elif suffix == ".xlsx":
                    markdown = _spreadsheet_markdown(data)
                else:
                    markdown = _decode_text(data)
                    if suffix == ".csv":
                        markdown = "```csv\n" + markdown.rstrip() + "\n```\n"
                if suffix == ".pdf":
                    # Symbol 글꼴의 표준 글머리표는 복원하고 해독되지 않은 글자는 OCR 대상으로 남긴다.
                    markdown = markdown.translate({0xF0B7: "•", 0xF02D: "-"})
                    if any(unicodedata.category(character) == "Co" for character in markdown):
                        raise ValueError("PDF 글꼴의 문자가 해독되지 않았습니다. 읽을 수 있는 페이지 이미지로 로컬 OCR이 필요합니다.")
                normalized = normalize_document_text(markdown)
                if not normalized:
                    raise ValueError("문서 본문이 비어 있습니다.")
                family, version = document_identity(source_path, markdown)
                record.update({
                    "title": PurePosixPath(source_path).stem, "family_key": f"{family}::{suffix.lstrip('.')}",
                    "source_key": re.sub(r"\.(?:zip|7z|tgz|tar(?:\.gz)?)!/", "/", source_path, flags=re.IGNORECASE).casefold(),
                    "version": list(version), "content_hash": hashlib.sha256(normalized.encode("utf-8")).hexdigest(),
                    "status": "candidate", "reason": "", "_markdown": markdown,
                })
                candidates.append(record)
            except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, pymupdf.FileDataError) as error:
                record["reason"] = str(error)
            inventory["status"] = record["status"]
            inventory["reason"] = record["reason"]

    for path in sorted(source_root.rglob("*")):
        if path.is_file():
            relative = path.relative_to(source_root).as_posix()
            stat = path.stat()
            excluded_path = any(part.casefold() in excluded for part in path.relative_to(source_root).parts[:-1])
            excluded_file = path.stem.casefold() in excluded_names
            suffix = path.suffix.casefold()
            archive_suffix = ".tar.gz" if path.name.casefold().endswith(".tar.gz") else suffix
            data = path.read_bytes() if not excluded_path and not excluded_file and suffix in DOCUMENT_EXTENSIONS else None
            reason = (
                "설정에서 제외한 프로그램·로그·설정·테스트 디렉터리" if excluded_path
                else "설정에서 제외한 파일명" if excluded_file else ""
            )
            ingest(relative, stat.st_size, stat.st_mtime, data, reason=reason)
            if not excluded_path and archive_suffix in ARCHIVE_EXTENSIONS:
                archive_inventory = manifest["inventory"][-1]
                try:
                    if archive_suffix == ".zip":
                        with zipfile.ZipFile(path) as archive:
                            for member in archive.infolist():
                                if not member.is_dir():
                                    member_path = PurePosixPath(member.filename)
                                    excluded_member = (
                                        any(part.casefold() in excluded for part in member_path.parts[:-1])
                                        or member_path.stem.casefold() in excluded_names
                                    )
                                    member_data = archive.read(member) if not excluded_member and member_path.suffix.casefold() in DOCUMENT_EXTENSIONS else None
                                    modified = datetime(*member.date_time).timestamp()
                                    ingest(relative + "!/" + member.filename, member.file_size, modified, member_data, reason="설정에서 제외한 압축 내부 디렉터리·파일" if excluded_member else "")
                    elif archive_suffix == ".7z":
                        with py7zr.SevenZipFile(path) as archive:
                            members = [member for member in archive.list() if not member.is_directory]
                            targets = []
                            for member in members:
                                member_path = PurePosixPath(member.filename.replace("\\", "/"))
                                if (
                                    not any(part.casefold() in excluded for part in member_path.parts[:-1])
                                    and member_path.stem.casefold() not in excluded_names
                                    and member_path.suffix.casefold() in DOCUMENT_EXTENSIONS
                                ):
                                    if member_path.is_absolute() or PureWindowsPath(member.filename).drive or ".." in member_path.parts:
                                        raise ValueError("안전하지 않은 압축 내부 문서 경로입니다.")
                                    targets.append(member.filename)
                            with TemporaryDirectory() as temporary:
                                if targets:
                                    archive.extract(path=temporary, targets=targets)
                                for member in members:
                                    member_data = (Path(temporary) / member.filename).read_bytes() if member.filename in targets else None
                                    ingest(relative + "!/" + member.filename, member.uncompressed, stat.st_mtime, member_data)
                    else:
                        # 대형 배포용 tgz는 뒤로 탐색하지 않고 한 번만 순회한다.
                        with tarfile.open(path, mode="r|*") as archive:
                            for member in archive:
                                if member.isfile():
                                    member_path = PurePosixPath(member.name)
                                    excluded_member = (
                                        any(part.casefold() in excluded for part in member_path.parts[:-1])
                                        or member_path.stem.casefold() in excluded_names
                                    )
                                    member_data = None
                                    if not excluded_member and member_path.suffix.casefold() in DOCUMENT_EXTENSIONS:
                                        stream = archive.extractfile(member)
                                        if stream is not None:
                                            member_data = stream.read()
                                    ingest(relative + "!/" + member.name, member.size, member.mtime, member_data, reason="설정에서 제외한 압축 내부 디렉터리·파일" if excluded_member else "")
                except (OSError, ValueError, RuntimeError, tarfile.TarError, zipfile.BadZipFile, py7zr.exceptions.ArchiveError) as error:
                    archive_inventory.update({"status": "failed", "reason": f"압축 파일 조사 실패: {error}"})

    selected_by_family: dict[str, dict[str, Any]] = {}
    selected_by_source: dict[str, dict[str, Any]] = {}
    ranked_candidates = sorted(candidates, key=lambda item: (tuple(item["version"]), item["source_modified"], item["source_path"]), reverse=True)
    for record in ranked_candidates:
        existing = selected_by_family.get(record["family_key"])
        same_source = selected_by_source.get(record["source_key"])
        if existing is not None and record["version"] and existing["version"] and tuple(record["version"]) < tuple(existing["version"]):
            record.update({"status": "superseded", "selected_path": existing["source_path"], "reason": "같은 문서 계열의 최신 명시 버전을 선택함"})
        elif same_source is not None:
            record.update({"status": "superseded", "selected_path": same_source["source_path"], "reason": "동일 원본 경로와 형식의 최신 수정 문서를 선택함"})
        else:
            record["status"] = "selected"
            selected_by_family.setdefault(record["family_key"], record)
            selected_by_source[record["source_key"]] = record
    # 최신 원문을 먼저 선택해야 다른 계열과 내용이 같은 최신판의 구판이 다시 선택되지 않는다.
    selected_by_hash: dict[str, dict[str, Any]] = {}
    for record in ranked_candidates:
        if record["status"] == "selected":
            duplicate = selected_by_hash.get(record["content_hash"])
            if duplicate is not None:
                record.update({"status": "duplicate", "selected_path": duplicate["source_path"], "reason": "정규화한 원문 내용이 동일함"})
            else:
                selected_by_hash[record["content_hash"]] = record
    for record in manifest["documents"]:
        markdown = record.pop("_markdown", None)
        if record["status"] == "selected":
            slug = re.sub(r"[^\w.-]+", "-", record["family_key"], flags=re.UNICODE).strip(".-")[:140]
            filename = f"{slug}-{record['content_hash'][:10]}.md"
            (output_root / filename).write_text(markdown, encoding="utf-8", newline="\n")
            record["markdown_path"] = filename
    documents_by_path = {record["source_path"]: record for record in manifest["documents"]}
    for item in manifest["inventory"]:
        if item["source_path"] in documents_by_path:
            record = documents_by_path[item["source_path"]]
            item.update({"status": record["status"], "reason": record["reason"]})
    manifest["summary"] = dict(Counter(record["status"] for record in manifest["documents"]))
    manifest["summary"]["inventoried_files"] = len(manifest["inventory"])
    if previous_manifest is not None and previous_manifest["source_root"] == str(source_root):
        selected_files = {record["markdown_path"] for record in manifest["documents"] if record["status"] == "selected"}
        current_sources = {record["source_path"]: record["status"] for record in manifest["documents"]}
        for previous in previous_manifest["documents"]:
            filename = previous.get("markdown_path")
            if filename and filename not in selected_files and current_sources.get(previous["source_path"]) in {"selected", "superseded", "duplicate"}:
                stale_file = (output_root / filename).resolve()
                if not stale_file.is_relative_to(output_root) or stale_file.suffix != ".md":
                    raise ValueError("기존 변환 기록의 Markdown 경로가 관리 폴더 밖을 가리킵니다.")
                stale_file.unlink(missing_ok=True)
    (output_root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest
