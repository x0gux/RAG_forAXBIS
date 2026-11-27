"""Markdown 원문의 구조와 실제 줄 위치를 유지하며 등록용 청크로 분할한다."""

import re
from collections.abc import Callable
from uuid import UUID, uuid4

from markdown_it import MarkdownIt

from app.core.config import Settings, settings
from app.schemas import ManualChunk, ManualCreateRequest
from app.services import ManualInputError


def split_text(
    content: str, start_line: int, limit: int,
    token_counter: Callable[[str], int] | None, token_limit: int,
) -> list[tuple[str, int, int]]:
    """본문과 중간 공백을 글자·토큰 한도 안에서 나누고 원문 줄 범위를 계산한다."""
    parts = []
    offset = 0
    line_number = start_line
    while offset < len(content):
        stop = min(offset + limit, len(content))
        if token_counter is not None and token_counter(content[offset:stop]) > token_limit:
            lower, upper = offset + 1, stop - 1
            stop = offset
            while lower <= upper:
                middle = (lower + upper) // 2
                if token_counter(content[offset:middle]) <= token_limit:
                    stop = middle
                    lower = middle + 1
                else:
                    upper = middle - 1
            if stop == offset:
                raise ManualInputError("본문의 한 글자도 임베딩 토큰 한도에 들어가지 않습니다. 모델 입력 길이 설정을 확인해 주세요.")
        if stop < len(content):
            window = content[offset:stop]
            minimum = max(1, len(window) // 2)
            boundary = window.rfind("\n") + 1
            if boundary < minimum:
                sentences = list(re.finditer(r"[.!?。！？](?:\s+|$)", window))
                boundary = sentences[-1].end() if sentences else 0
            if boundary < minimum:
                whitespace = list(re.finditer(r"\s+", window))
                boundary = whitespace[-1].end() if whitespace else 0
            # 경계를 바꾸면 토큰 병합 결과도 달라질 수 있으므로 최종 조각을 다시 확인한다.
            if boundary >= minimum and (
                token_counter is None or token_counter(window[:boundary]) <= token_limit
            ):
                stop = offset + boundary
        part = content[offset:stop]
        last_line = line_number + part.count("\n") - int(part.endswith("\n"))
        parts.append((part, line_number, max(line_number, last_line)))
        line_number += part.count("\n")
        offset = stop
    return parts


def split_table(
    lines: list[str], start_line: int, limit: int,
    token_counter: Callable[[str], int] | None, token_limit: int,
) -> list[tuple[str, int, int]]:
    """표의 헤더를 반복하고 행을 보존하며 후속 청크에는 실제 데이터 행 위치를 담는다."""
    header = "\n".join(lines[:2])
    if len(header) > limit or (token_counter is not None and token_counter(header) > token_limit):
        raise ManualInputError("표 헤더가 분할 한도를 초과했습니다. 표의 열을 나누거나 JSON의 표 크기 한도를 조정해 주세요.")

    parts = []
    rows: list[str] = []
    first_row = start_line
    for index, row in enumerate(lines[2:], start=2):
        single_row = header + "\n" + row
        if len(single_row) > limit or (
            token_counter is not None and token_counter(single_row) > token_limit
        ):
            raise ManualInputError("표의 한 행이 분할 한도를 초과했습니다. 긴 셀의 내용을 정리하거나 JSON의 표 크기 한도를 조정해 주세요.")
        candidate = "\n".join([header, *rows, row])
        if rows and (len(candidate) > limit or (
            token_counter is not None and token_counter(candidate) > token_limit
        )):
            parts.append(("\n".join([header, *rows]), first_row, start_line + index - 1))
            rows = []
            first_row = start_line + index
        rows.append(row)
    if rows or not parts:
        content = "\n".join([header, *rows]) if rows else header
        parts.append((content, first_row, start_line + len(lines) - 1))
    return parts


def split_markdown(
    payload: ManualCreateRequest, manual_id: UUID, *, config: Settings = settings,
    token_counter: Callable[[str], int] | None = None,
) -> list[ManualChunk]:
    """같은 절의 연속 문단을 묶어 분할하고 표·코드 구조와 페이지·줄 출처를 보존한다."""
    # CommonMark와 같은 CRLF·CR·LF 기준을 사용해야 복사된 특수 문자가 줄 위치를 밀지 않는다.
    lines = re.split(r"\r\n?|\n", payload.markdown)
    tokens = MarkdownIt("commonmark").enable("table").parse(payload.markdown)
    headings: list[tuple[int, str]] = []
    page_number = None
    blocks = []
    token_index = 0
    cursor = 0
    while token_index < len(tokens):
        token = tokens[token_index]
        start, end = token.map
        section_path = [title for _, title in headings]
        if start > cursor:
            blocks.append((cursor, start, "text", section_path, page_number))

        block_tokens = [token]
        token_index += 1
        if token.nesting == 1:
            depth = 1
            while depth:
                nested = tokens[token_index]
                block_tokens.append(nested)
                depth += nested.nesting
                token_index += 1
        if token.type == "heading_open":
            level = int(token.tag[1])
            while headings and headings[-1][0] >= level:
                headings.pop()
            headings.append((level, block_tokens[1].content))
        elif token.type == "html_block" and (
            page_match := re.fullmatch(
                r"<!--\s*page\s*:\s*([0-9]+)\s*-->",
                "\n".join(lines[start:end]).strip(), re.IGNORECASE,
            )
        ):
            page_number = int(page_match.group(1))
            if page_number < 1:
                raise ManualInputError("페이지 표식의 번호는 1 이상이어야 합니다.")
        elif token.type != "hr":
            block_type = "list" if token.type in ("bullet_list_open", "ordered_list_open") else "text"
            structured_types = {"table_open": "table", "fence": "code", "code_block": "code"}
            position = start
            # 목록·인용문 안의 표와 코드도 일반 본문 분할에 섞여 잘리지 않게 분리한다.
            for nested in block_tokens:
                if nested.type in structured_types:
                    nested_start, nested_end = nested.map
                    if position < nested_start:
                        blocks.append((position, nested_start, block_type, section_path, page_number))
                    blocks.append((nested_start, nested_end, structured_types[nested.type], section_path, page_number))
                    position = nested_end
            if position < end:
                blocks.append((position, end, block_type, section_path, page_number))
        cursor = end
    if cursor < len(lines):
        blocks.append((cursor, len(lines), "text", [title for _, title in headings], page_number))

    merged_blocks = []
    for start, end, block_type, section_path, page_number in blocks:
        if merged_blocks:
            previous_start, previous_end, previous_type, previous_section, previous_page = merged_blocks[-1]
            if (
                previous_type == block_type == "text" and previous_section == section_path
                and previous_page == page_number and previous_end <= start
                and not any(line.strip() for line in lines[previous_end:start])
            ):
                # PDF의 짧은 연속 문단을 함께 나누어 문맥과 문단 사이 공백을 보존한다.
                merged_blocks[-1] = (previous_start, end, block_type, section_path, page_number)
            else:
                merged_blocks.append((start, end, block_type, section_path, page_number))
        else:
            merged_blocks.append((start, end, block_type, section_path, page_number))

    chunks = []
    for start, end, block_type, section_path, page_number in merged_blocks:
        while start < end and not lines[start].strip():
            start += 1
        while end > start and not lines[end - 1].strip():
            end -= 1
        content = "\n".join(lines[start:end])
        if content.strip():
            if block_type == "table":
                parts = split_table(
                    lines[start:end], start + 1, config.manual_table_max_characters,
                    token_counter, config.embedding_max_length,
                )
            else:
                # 코드도 원문을 모두 보존해 나누며 각 조각에는 실제 원본 줄 위치를 기록한다.
                parts = split_text(
                    content, start + 1, config.manual_chunk_max_characters,
                    token_counter, config.embedding_max_length,
                )
            for part, line_start, line_end in parts:
                chunks.append(ManualChunk(
                    manual_id=manual_id, chunk_id=uuid4(), title=payload.title,
                    page_number=page_number, content=part, section_path=section_path,
                    line_start=line_start, line_end=line_end, chunk_index=len(chunks),
                    block_type=block_type, source_filename=payload.filename,
                ))
    if not chunks:
        raise ManualInputError("등록할 본문이 없습니다. Markdown에 제목 외의 문단이나 표를 추가해 주세요.")
    return chunks
