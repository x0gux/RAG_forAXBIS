"""Markdown에 명시된 문서 식별 정보를 외부 AI 호출 없이 추출한다."""

import re
from pathlib import PurePosixPath

from markdown_it import MarkdownIt

from app.schemas import ManualCreateRequest, ManualMetadata

METADATA_LABELS = {
    "manufacturers": {
        "manufacturer", "manufacturers", "제조사", "제조업체", "제조업체명",
        "メーカー", "メーカ", "製造元", "制造商", "製造商",
    },
    "robot_models": {
        "robot model", "robot models", "equipment model", "equipment models",
        "applicable model", "applicable models", "model", "models",
        "로봇 모델", "로봇 모델명", "장비 모델", "적용 모델", "모델", "모델명",
        "適用機種", "機種", "机器人型号", "機器人型號", "设备型号",
    },
    "manual_versions": {
        "manual version", "manual versions", "document version", "document versions",
        "manual revision", "document revision", "version", "revision", "rev",
        "매뉴얼 버전", "문서 버전", "개정 번호", "개정판", "판본",
        "版数", "文書版", "修订版本", "修订版", "版本",
    },
}
UNKNOWN_VALUES = {
    "", "-", "--", "—", "n/a", "none", "null", "unknown", "not specified", "tbd",
    "미확인", "미상", "없음", "不明", "未知", "未確認",
}


def extract_manual_metadata(payload: ManualCreateRequest) -> ManualMetadata:
    """명시적인 식별 라벨에서 복수 값을 읽고 코드 예시·추측·미확인 값은 제외한다."""
    lines = re.split(r"\r\n?|\n", payload.markdown)
    tokens = MarkdownIt("commonmark").enable("table").parse(payload.markdown)
    ignored_lines = set()
    for token in tokens:
        if token.type in {"fence", "code_block", "html_block"} and token.map is not None:
            ignored_lines.update(range(*token.map))

    # 파일명도 명시적인 키가 있을 때만 읽으며 일반적인 브랜드·모델 이름을 추측하지 않는다.
    identity_lines = [
        *PurePosixPath(payload.filename).stem.split("__"), *payload.title.split("__"),
    ]
    identity_lines.extend("" if index in ignored_lines else line for index, line in enumerate(lines))
    labels = {
        label.replace(" ", "").casefold(): field
        for field, field_labels in METADATA_LABELS.items() for label in field_labels
    }
    values: dict[str, list[str]] = {field: [] for field in METADATA_LABELS}
    pending_field = None
    pending_indent = None
    for line in identity_lines:
        indentation = len(line) - len(line.lstrip())
        line = line.strip()
        if line.startswith("|") and line.endswith("|"):
            cells = line.strip("|").split("|")
            line = cells[0] + ":" + cells[1] if len(cells) == 2 else ""
        line = re.sub(r"^#{1,6}\s+|\s+#+$", "", line)
        bullet = re.match(r"^(?:[-+*]|\d+[.)])\s+(.+)$", line)
        if bullet is not None:
            line = bullet.group(1)
        if bullet is not None and pending_indent is not None and indentation > pending_indent:
            # 모델 항목 아래에 붙은 설명용 하위 목록은 식별 정보에 포함하지 않는다.
            continue
        match = re.fullmatch(r"(.+?)\s*[:：=]\s*(.*)", line)
        field = None
        value = ""
        if match is not None:
            label = match.group(1).strip().strip("*_`").strip().rstrip(".")
            label = re.sub(r"[\s_-]+", "", label).casefold()
            field = labels.get(label)
            value = match.group(2).strip().strip("*_`").strip()
            pending_field = field if not value else None
            pending_indent = None
        elif bullet is not None and pending_field is not None:
            if pending_indent is None:
                pending_indent = indentation
            if indentation == pending_indent:
                field = pending_field
                value = line
            else:
                pending_field = None
                pending_indent = None
        else:
            pending_field = None
            pending_indent = None

        if field is not None and value:
            if value.startswith("[") and value.endswith("]"):
                value = value[1:-1]
            # 제조사 이름의 쉼표와 모델명의 공백·슬래시는 식별자의 일부로 보존한다.
            separator = r"[;；、]" if field == "manufacturers" else r"[,;，；、]"
            for item in re.split(separator, value):
                item = item.strip().strip("*_`'\"").strip()
                if item.casefold() not in UNKNOWN_VALUES:
                    values[field].append(item)
    return ManualMetadata.model_validate(values)
