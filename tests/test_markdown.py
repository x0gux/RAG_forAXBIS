"""Markdown 분할 시 본문·표 구조와 제목·페이지·줄 출처가 보존되는지 검증한다."""

import os
import unittest
from uuid import UUID
from unittest.mock import patch

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-markdown-test-key"}),
):
    from app.core.config import Settings
    from app.schemas import ManualCreateRequest
    from app.services import ManualInputError
    from app.services.markdown import split_markdown


class MarkdownSplitTests(unittest.TestCase):
    """실제 Markdown 구문을 등록용 청크로 바꾸는 의미와 원문 보존을 확인한다."""

    def setUp(self) -> None:
        """추가 문서 정보와 외부 모델·DB 없이 파일 원문과 작은 분할 한도를 준비한다."""
        self.manual_id = UUID(int=10)
        self.payload = ManualCreateRequest(
            title="manual", filename="manual.md", markdown="검증할 원문입니다.",
        )
        self.config = Settings(
            _env_file=None, manual_chunk_max_characters=1000, manual_table_max_characters=1800,
        )

    def byte_token_count(self, content: str) -> int:
        """다국어와 특수 토큰 비용을 포함하는 결정적인 오프라인 계산값을 반환한다."""
        return len(content.encode("utf-8")) + 2

    def test_paragraphs_keep_metadata_section_paths_and_real_lines(self) -> None:
        """제목 계층·다국어 문단·빈 줄을 원래 문서의 줄 출처와 연결한다."""
        markdown = "# 장비 매뉴얼\n\n첫 문단입니다.\nSecond line.\n\n## 통신 설정\n\n通信参数 P100。\n\n# 안전\n\n전원을 끄세요."
        chunks = split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id)
        self.assertEqual([chunk.content for chunk in chunks], [
            "첫 문단입니다.\nSecond line.", "通信参数 P100。", "전원을 끄세요.",
        ])
        self.assertEqual([chunk.section_path for chunk in chunks], [
            ["장비 매뉴얼"], ["장비 매뉴얼", "통신 설정"], ["안전"],
        ])
        self.assertEqual([(chunk.line_start, chunk.line_end) for chunk in chunks], [(3, 4), (8, 8), (12, 12)])
        self.assertTrue(all(chunk.page_number is None for chunk in chunks))
        self.assertTrue(all(chunk.manual_id == self.manual_id for chunk in chunks))
        self.assertTrue(all(chunk.source_filename == "manual.md" for chunk in chunks))
        self.assertEqual([chunk.chunk_index for chunk in chunks], list(range(len(chunks))))
        self.assertEqual(len({chunk.chunk_id for chunk in chunks}), len(chunks))

    def test_setext_headings_and_reference_definitions_are_preserved(self) -> None:
        """밑줄 제목을 인식하고 링크 정의처럼 토큰으로 드러나지 않는 원문도 보존한다."""
        markdown = "Equipment\n=========\n\nRead [setup][link].\n\n[link]: https://offline.invalid/setup\n"
        chunks = split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id)
        self.assertEqual(chunks[0].section_path, ["Equipment"])
        self.assertIn("Read [setup][link].", chunks[0].content)
        self.assertTrue(any("[link]: https://offline.invalid/setup" in chunk.content for chunk in chunks))

    def test_adjacent_paragraphs_keep_context_and_structural_boundaries(self) -> None:
        """같은 절의 짧은 문단을 묶고 제목·페이지·표·코드의 경계는 지킨다."""
        markdown = "# Guide\n\nFirst paragraph.\n\nSecond paragraph.\n\n<!-- page: 2 -->\n\nThird paragraph.\n\nFourth paragraph.\n\n```text\ncode\n```\n\nLast paragraph."
        chunks = split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id)
        self.assertEqual([chunk.content for chunk in chunks], [
            "First paragraph.\n\nSecond paragraph.", "Third paragraph.\n\nFourth paragraph.",
            "```text\ncode\n```", "Last paragraph.",
        ])
        self.assertEqual([chunk.page_number for chunk in chunks], [None, 2, 2, 2])
        self.assertEqual([(chunk.line_start, chunk.line_end) for chunk in chunks], [(3, 5), (9, 11), (13, 15), (17, 17)])

    def test_only_explicit_page_markers_set_page_numbers(self) -> None:
        """복사된 본문의 숫자를 페이지로 추측하지 않고 명시된 표식만 사용한다."""
        markdown = "# Guide\n\nPage 88 is mentioned here.\n\n<!-- page: 12 -->\n\nSet P100.\n\n<!-- PAGE: 13 -->\n\nRestart."
        chunks = split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id)
        self.assertEqual([chunk.page_number for chunk in chunks], [None, 12, 13])
        self.assertEqual([chunk.line_start for chunk in chunks], [3, 7, 11])
        self.assertFalse(any("<!--" in chunk.content for chunk in chunks))

    def test_code_fences_and_indentation_are_not_interpreted_as_metadata(self) -> None:
        """코드의 제목·페이지 표식과 들여쓰기를 코드 원문으로 유지한다."""
        markdown = "# Guide\n\n```text\n# not a heading\n<!-- page: 99 -->\n  keep spaces\n```\n\n    indented code\n\nNormal text."
        chunks = split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id)
        self.assertEqual([chunk.block_type for chunk in chunks], ["code", "code", "text"])
        self.assertEqual(chunks[0].content, "```text\n# not a heading\n<!-- page: 99 -->\n  keep spaces\n```")
        self.assertEqual(chunks[1].content, "    indented code")
        self.assertTrue(all(chunk.page_number is None for chunk in chunks))
        self.assertTrue(all(chunk.section_path == ["Guide"] for chunk in chunks))

    def test_long_multilingual_paragraph_is_split_without_losing_content(self) -> None:
        """공백 없는 다국어 원문도 문자 한도 안에서 끝까지 보존한다."""
        content = "通信설정ABC" * 30
        config = self.config.model_copy(update={"manual_chunk_max_characters": 31})
        chunks = split_markdown(
            self.payload.model_copy(update={"markdown": content}), self.manual_id, config=config,
        )
        self.assertGreater(len(chunks), 1)
        self.assertEqual("".join(chunk.content for chunk in chunks), content)
        self.assertTrue(all(len(chunk.content) <= 31 for chunk in chunks))
        self.assertTrue(all(chunk.line_start == chunk.line_end == 1 for chunk in chunks))

    def test_sentence_and_line_splits_preserve_all_paragraph_characters(self) -> None:
        """문장·줄 경계로 나누어도 문장 사이 공백과 줄바꿈을 버리지 않는다."""
        content = "First sentence. Second sentence.\nThird sentence. Fourth sentence."
        config = self.config.model_copy(update={"manual_chunk_max_characters": 24})
        chunks = split_markdown(
            self.payload.model_copy(update={"markdown": content}), self.manual_id, config=config,
        )
        self.assertEqual("".join(chunk.content for chunk in chunks), content)
        self.assertTrue(all(len(chunk.content) <= 24 for chunk in chunks))
        self.assertEqual(chunks[-1].line_end, 2)

    def test_copied_unicode_separators_remain_text_without_shifting_lines(self) -> None:
        """복사된 특수 구분 문자를 가짜 줄로 세어 본문을 누락하거나 제목과 바꾸지 않는다."""
        for separator in ("\u2028", "\u2029", "\x0c"):
            with self.subTest(separator=repr(separator)):
                markdown = f"A{separator}B\n# Heading\nC"
                chunks = split_markdown(
                    self.payload.model_copy(update={"markdown": markdown}), self.manual_id,
                )
                self.assertEqual([chunk.content for chunk in chunks], [f"A{separator}B", "C"])
                self.assertEqual([(chunk.line_start, chunk.line_end) for chunk in chunks], [(1, 1), (3, 3)])
                self.assertEqual(chunks[0].section_path, [])
                self.assertEqual(chunks[1].section_path, ["Heading"])

    def test_all_commonmark_line_endings_produce_the_same_source_lines(self) -> None:
        """CRLF·CR·LF 원문 모두 동일한 실제 줄 번호와 문단 경계를 제공한다."""
        for newline in ("\r\n", "\r", "\n"):
            with self.subTest(newline=repr(newline)):
                markdown = newline.join(["# Heading", "", "Body A", "Body B", ""])
                chunks = split_markdown(
                    self.payload.model_copy(update={"markdown": markdown}), self.manual_id,
                )
                self.assertEqual(len(chunks), 1)
                self.assertEqual(chunks[0].content, "Body A\nBody B")
                self.assertEqual((chunks[0].line_start, chunks[0].line_end), (3, 4))

    def test_whitespace_only_slices_keep_long_internal_spacing(self) -> None:
        """본문 내부의 긴 공백도 독립 조각이라는 이유로 버리지 않고 그대로 보존한다."""
        content = "A" + " " * 80 + "B"
        config = self.config.model_copy(update={"manual_chunk_max_characters": 20})
        chunks = split_markdown(
            self.payload.model_copy(update={"markdown": content}), self.manual_id, config=config,
        )
        self.assertEqual("".join(chunk.content for chunk in chunks), content)
        self.assertTrue(all(len(chunk.content) <= 20 for chunk in chunks))
        self.assertTrue(all(chunk.line_start == chunk.line_end == 1 for chunk in chunks))

    def test_large_table_repeats_headers_and_keeps_each_row_once(self) -> None:
        """표를 행 단위로 나눠 헤더와 셀을 유지하고 행 출처를 올바르게 표시한다."""
        header = ["| Parameter | Value |", "| --- | --- |"]
        rows = [f"| P{index:03} | {index} |" for index in range(10)]
        markdown = "\n".join([*header, *rows])
        config = self.config.model_copy(update={"manual_table_max_characters": 70})
        chunks = split_markdown(
            self.payload.model_copy(update={"markdown": markdown}), self.manual_id, config=config,
        )
        self.assertGreater(len(chunks), 1)
        actual_rows = []
        for index, chunk in enumerate(chunks):
            self.assertEqual(chunk.block_type, "table")
            self.assertLessEqual(len(chunk.content), 70)
            self.assertEqual(chunk.content.splitlines()[:2], header)
            actual_rows.extend(chunk.content.splitlines()[2:])
            self.assertEqual(markdown.splitlines()[chunk.line_end - 1], chunk.content.splitlines()[-1])
            if index:
                self.assertEqual(markdown.splitlines()[chunk.line_start - 1], chunk.content.splitlines()[2])
        self.assertEqual(actual_rows, rows)

    def test_escaped_pipes_and_lists_remain_raw_markdown(self) -> None:
        """이스케이프한 표 구분 문자와 중첩 목록 들여쓰기를 원문대로 보관한다."""
        table = "| Command | Meaning |\n| --- | --- |\n| A\\|B | either |"
        items = "- First\n  - Nested\n- Second"
        chunks = split_markdown(
            self.payload.model_copy(update={"markdown": table + "\n\n" + items}), self.manual_id,
        )
        self.assertEqual([(chunk.block_type, chunk.content) for chunk in chunks], [("table", table), ("list", items)])

    def test_table_and_code_nested_in_containers_keep_structural_boundaries(self) -> None:
        """인용문·목록 안의 표와 코드도 본문 조각에 섞여 잘리지 않게 보관한다."""
        markdown = "> Reference\n>\n> | Key | Value |\n> | --- | --- |\n> | P100 | 1 |\n\n- Step\n\n  ```text\n  # literal\n  ```\n\n- Finish"
        chunks = split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id)
        self.assertEqual([chunk.block_type for chunk in chunks], ["text", "table", "list", "code", "list"])
        self.assertEqual(chunks[1].content, "> | Key | Value |\n> | --- | --- |\n> | P100 | 1 |")
        self.assertEqual(chunks[3].content, "  ```text\n  # literal\n  ```")
        self.assertEqual((chunks[1].line_start, chunks[1].line_end), (3, 5))
        self.assertEqual((chunks[3].line_start, chunks[3].line_end), (9, 11))

    def test_token_budget_splits_paragraphs_and_lists_with_special_token_cost(self) -> None:
        """글자 한도보다 토큰 한도가 작아도 다국어 문단과 목록 전체를 분할한다."""
        for content in ("参数설정" * 30, "- " + "参数설정 " * 30):
            with self.subTest(content=content[:8]):
                config = self.config.model_copy(update={"embedding_max_length": 35})
                chunks = split_markdown(
                    self.payload.model_copy(update={"markdown": content}), self.manual_id,
                    config=config, token_counter=self.byte_token_count,
                )
                self.assertGreater(len(chunks), 1)
                self.assertTrue(all(self.byte_token_count(chunk.content) <= 35 for chunk in chunks))
                self.assertEqual("".join(chunk.content for chunk in chunks), content)

    def test_token_budget_splits_table_rows_with_headers_included(self) -> None:
        """표 헤더의 토큰 비용까지 계산해 행을 나누고 본문 셀을 보존한다."""
        header = ["| Key | Value |", "| --- | --- |"]
        rows = [f"| P{index} | 설정 |" for index in range(5)]
        config = self.config.model_copy(update={"embedding_max_length": 58})
        chunks = split_markdown(
            self.payload.model_copy(update={"markdown": "\n".join([*header, *rows])}),
            self.manual_id, config=config, token_counter=self.byte_token_count,
        )
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(self.byte_token_count(chunk.content) <= 58 for chunk in chunks))
        self.assertEqual([row for chunk in chunks for row in chunk.content.splitlines()[2:]], rows)

    def test_unbreakable_table_row_fails_instead_of_truncating(self) -> None:
        """표의 한 행이 한도를 넘으면 내용 일부만 저장하지 않고 등록을 거부한다."""
        config = self.config.model_copy(update={"manual_chunk_max_characters": 25, "manual_table_max_characters": 40})
        documents = [
            "| A | B |\n| --- | --- |\n| " + "x" * 80 + " | 1 |",
        ]
        for markdown in documents:
            with self.subTest(markdown=markdown[:15]):
                with self.assertRaises(ManualInputError):
                    split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id, config=config)

    def test_long_code_preserves_every_character_and_source_lines(self) -> None:
        """긴 코드와 들여쓴 도움말을 글자·토큰 한도 안에서 누락 없이 나눈다."""
        for markdown in ("```text\n" + "parameter_name = 12\n" * 20 + "```", "    long parameter name\n" * 20):
            config = self.config.model_copy(update={"manual_chunk_max_characters": 60, "embedding_max_length": 40})
            chunks = split_markdown(
                self.payload.model_copy(update={"markdown": markdown}), self.manual_id,
                config=config, token_counter=self.byte_token_count,
            )
            self.assertGreater(len(chunks), 1)
            self.assertTrue(all(chunk.block_type == "code" for chunk in chunks))
            self.assertTrue(all(self.byte_token_count(chunk.content) <= 40 for chunk in chunks))
            self.assertEqual("".join(chunk.content for chunk in chunks), markdown.rstrip("\n"))
            for chunk in chunks:
                self.assertGreaterEqual(chunk.line_start, 1)
                self.assertLessEqual(chunk.line_end, len(markdown.splitlines()))

    def test_unbreakable_token_limit_fails_explicitly(self) -> None:
        """글자 기준으로 짧더라도 특수 토큰 포함 최소 입력이 안 들어가면 거부한다."""
        documents = ["설정", "```\nx\n```", "| A |\n| --- |\n| x |"]
        config = self.config.model_copy(update={"embedding_max_length": 2})
        for markdown in documents:
            with self.subTest(markdown=markdown):
                with self.assertRaises(ManualInputError):
                    split_markdown(
                        self.payload.model_copy(update={"markdown": markdown}), self.manual_id,
                        config=config, token_counter=self.byte_token_count,
                    )

    def test_heading_only_document_and_invalid_page_number_are_rejected(self) -> None:
        """본문이 없는 문서와 잘못된 명시 페이지 번호를 등록하지 않는다."""
        for markdown in ("# Heading\n\n---\n", "<!-- page: 0 -->\n\nBody"):
            with self.subTest(markdown=markdown):
                with self.assertRaises(ManualInputError):
                    split_markdown(self.payload.model_copy(update={"markdown": markdown}), self.manual_id)


if __name__ == "__main__":
    unittest.main()
