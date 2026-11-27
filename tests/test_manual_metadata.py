"""실제 Markdown 형식에서 명시된 식별 정보만 추출하는지 확인한다."""

import os
import unittest
from unittest.mock import patch

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "offline-metadata-key"}),
):
    from app.schemas import ManualCreateRequest, ManualMetadata
    from app.services.manual_metadata import extract_manual_metadata


class ManualMetadataExtractionTests(unittest.TestCase):
    """문단·제목·표·파일명의 명시 표기와 미확인·복수 값 처리를 검증한다."""

    def test_korean_headings_and_formatted_labels(self) -> None:
        """강조된 항목명과 제목에서 값을 읽고 모델명의 공백·슬래시를 보존한다."""
        payload = ManualCreateRequest(
            title="매뉴얼", filename="매뉴얼.md",
            markdown=(
                "# **제조사:** __Example Robotics__\n\n"
                "- **로봇 모델:** `R 100/10`, `R-200`; _R-300_\n\n"
                "## 문서버전: Rev.A\n"
            ),
        )
        metadata = extract_manual_metadata(payload)
        self.assertEqual(metadata.model_dump(), {
            "manufacturers": ["Example Robotics"],
            "robot_models": ["R 100/10", "R-200", "R-300"],
            "manual_versions": ["Rev.A"],
        })

    def test_key_value_tables_preserve_manufacturer_punctuation(self) -> None:
        """문서 정보 표의 제조사 이름을 손상시키지 않고 복수 모델을 추출한다."""
        payload = ManualCreateRequest(
            title="Guide", filename="guide.md",
            markdown=(
                "# Guide\n\n| Field | Value |\n| --- | --- |\n"
                "| Manufacturer | Example Robotics, Inc. |\n"
                "| Robot models | A-10, A-20 |\n"
                "| Manual revision | B.2 |\n"
            ),
        )
        metadata = extract_manual_metadata(payload)
        self.assertEqual(metadata.manufacturers, ["Example Robotics, Inc."])
        self.assertEqual(metadata.robot_models, ["A-10", "A-20"])
        self.assertEqual(metadata.manual_versions, ["B.2"])

    def test_explicit_filename_keys_and_title_do_not_duplicate_or_merge_fields(self) -> None:
        """명시적인 파일명 키를 각각 읽고 자동 문서명과 본문의 중복을 합친다."""
        title = "manufacturer=Example Robotics__robot_models=R-10,R-20__manual_version=1.0"
        payload = ManualCreateRequest(
            title=title, filename=title + ".md",
            markdown="Manufacturer: example robotics\nRobot models: r-10\nManual version: 1.0\n",
        )
        metadata = extract_manual_metadata(payload)
        self.assertEqual(metadata.model_dump(), {
            "manufacturers": ["Example Robotics"],
            "robot_models": ["R-10", "R-20"], "manual_versions": ["1.0"],
        })

    def test_multiline_lists_and_front_matter(self) -> None:
        """별도 YAML 의존성 없이 명시된 단순 목록과 인라인 목록을 처리한다."""
        payload = ManualCreateRequest(
            title="Guide", filename="guide.md",
            markdown=(
                "---\nmanufacturer: Example Robotics\nrobot_models:\n"
                "  - R-10\n  - R-20\nmanual_versions: ['1.0', '2.0']\n---\n\n"
                "# Guide\n\nUse the controller.\n"
            ),
        )
        metadata = extract_manual_metadata(payload)
        self.assertEqual(metadata.robot_models, ["R-10", "R-20"])
        self.assertEqual(metadata.manual_versions, ["1.0", "2.0"])

    def test_chinese_and_japanese_identity_labels(self) -> None:
        """다국어 항목명과 전각 구분자로 명시한 식별 정보를 처리한다."""
        for text in (
            "制造商：Example Robotics\n机器人型号：R-10，R-20\n修订版本：2.0",
            "メーカー: Example Robotics\n適用機種: R-10、R-20\n版数: 2.0",
        ):
            with self.subTest(text=text):
                metadata = extract_manual_metadata(ManualCreateRequest(
                    title="Guide", filename="guide.md", markdown=text,
                ))
                self.assertEqual(metadata.model_dump(), {
                    "manufacturers": ["Example Robotics"],
                    "robot_models": ["R-10", "R-20"], "manual_versions": ["2.0"],
                })

    def test_code_and_html_examples_do_not_identify_the_manual(self) -> None:
        """펜스·들여쓰기 코드와 HTML 예시의 항목을 문서 메타데이터로 오인하지 않는다."""
        payload = ManualCreateRequest(
            title="Example Robotics R-10", filename="Example Robotics_R-10_v1.0.md",
            markdown=(
                "# Examples\n\n```yaml\nmanufacturer: Code Maker\nrobot_models: Wrong-1\n```\n\n"
                "    Manual version: 9.9\n\n"
                "<!--\nManufacturer: Comment Maker\n-->\n\n"
                "Example Robotics R-10 is mentioned in this example.\n"
            ),
        )
        self.assertEqual(extract_manual_metadata(payload), ManualMetadata())

    def test_unknown_values_and_unrelated_versions_stay_unconfirmed(self) -> None:
        """미확인 표기와 펌웨어 버전·주변 장비 이름으로 문서 정보를 추측하지 않는다."""
        payload = ManualCreateRequest(
            title="Guide", filename="guide.md",
            markdown=(
                "Manufacturer: Unknown\nRobot models: N/A, 미확인, -\n"
                "Manual version: TBD\nFirmware version: 5.0\n"
                "This controller can communicate with Other Robotics R-900.\n"
            ),
        )
        self.assertEqual(extract_manual_metadata(payload), ManualMetadata())

    def test_list_context_stops_before_unrelated_bullets(self) -> None:
        """적용 모델 목록 이후의 일반 목록을 모델 이름으로 덧붙이지 않는다."""
        payload = ManualCreateRequest(
            title="Guide", filename="guide.md",
            markdown="Robot models:\n- R-10\n\n# Setup\n\n- Connect power\n- Restart\n",
        )
        self.assertEqual(extract_manual_metadata(payload).robot_models, ["R-10"])

    def test_multiple_manufacturers_and_unmodified_original(self) -> None:
        """명시된 복수 제조사를 보관하면서 원문과 파일명을 변경하지 않는다."""
        payload = ManualCreateRequest(
            title="Guide", filename="guide.md",
            markdown="Manufacturers: Example Robotics; Other Robotics\r\nRobot models: R-10\r\n",
        )
        original = payload.model_dump()
        metadata = extract_manual_metadata(payload)
        self.assertEqual(metadata.manufacturers, ["Example Robotics", "Other Robotics"])
        self.assertEqual(payload.model_dump(), original)

    def test_nested_list_descriptions_are_not_robot_models(self) -> None:
        """모델 항목의 하위 설명은 제외하고 같은 깊이의 모델만 수집한다."""
        payload = ManualCreateRequest(
            title="Guide", filename="guide.md",
            markdown=(
                "Robot models:\n- R-10\n  - Use the optional controller\n"
                "  - Manufacturer: Example in a nested description\n- R-20\n"
            ),
        )
        self.assertEqual(extract_manual_metadata(payload).model_dump(), {
            "manufacturers": [], "robot_models": ["R-10", "R-20"], "manual_versions": [],
        })


if __name__ == "__main__":
    unittest.main()
