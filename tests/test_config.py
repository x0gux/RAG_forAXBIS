"""임시 JSON과 가짜 비밀값으로 공통 설정의 로딩·검증을 확인한다."""

import json
import os
from pathlib import Path
from contextlib import nullcontext
import tempfile
import unittest
from unittest.mock import patch

from psycopg.conninfo import conninfo_to_dict
from pydantic import ValidationError

# 공통 설정 모듈을 가져오는 동안에도 실제 비밀값은 사용하지 않는다.
with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {
        "DATABASE_PASSWORD": "test-database-key",
        "POSTGRES_ADMIN_PASSWORD": "test-admin-key",
        "QDRANT_API_KEY": "test-vector-key",
        "LLM_API_KEY": "test-model-key",
        "OPENAI_API_KEY": "",
        "ANTHROPIC_API_KEY": "",
    }),
):
    from app.core.config import PROJECT_ROOT, Settings


class JsonConfigurationTests(unittest.TestCase):
    """공개 JSON 설정과 비밀 환경변수의 책임 분리를 검증한다."""

    def setUp(self) -> None:
        """테스트마다 독립적인 JSON 파일과 가짜 비밀 환경변수를 준비한다."""
        directory = tempfile.TemporaryDirectory(prefix="llmrag-config-")
        self.addCleanup(directory.cleanup)
        self.json_path = Path(directory.name) / "settings.json"
        self.values = json.loads(
            (PROJECT_ROOT / "config/settings.json").read_text(encoding="utf-8")
        )
        self.json_path.write_text(json.dumps(self.values), encoding="utf-8")
        environment = patch.dict(os.environ, {
            "DATABASE_PASSWORD": "test-database-key",
            "POSTGRES_ADMIN_PASSWORD": "test-admin-key",
            "QDRANT_API_KEY": "test-vector-key",
            "LLM_API_KEY": "test-model-key",
            "OPENAI_API_KEY": "",
            "ANTHROPIC_API_KEY": "",
        })
        environment.start()
        self.addCleanup(environment.stop)
        json_path = self.json_path

        class TestSettings(Settings):
            """실제 .env 대신 테스트의 JSON 파일과 가짜 환경변수만 읽는다."""

            model_config = {**Settings.model_config, "json_file": json_path, "env_file": None}

        self.settings_type = TestSettings

    def test_json_values_and_project_relative_paths(self) -> None:
        """공개값은 JSON에서 읽고 상대 모델 경로는 프로젝트 루트로 해석한다."""
        settings = self.settings_type()
        self.assertEqual(str(settings.server_url).rstrip("/"), self.values["server_url"].rstrip("/"))
        self.assertEqual(settings.postgres_port, self.values["postgres_port"])
        for field in ("embedding_model", "reranker_model", "models_directory"):
            with self.subTest(field=field):
                expected = (PROJECT_ROOT / self.values[field]).resolve()
                self.assertEqual(Path(getattr(settings, field)), expected)

    def test_json_server_change_reaches_launcher(self) -> None:
        """JSON의 주소 변경이 실행 함수의 바인딩 인자로 전달되는지 확인한다."""
        ui_directory = tempfile.TemporaryDirectory(prefix="llmrag-config-ui-")
        self.addCleanup(ui_directory.cleanup)
        self.values["server_url"] = "http://localhost:8123"
        self.values["ui_export_directory"] = ui_directory.name
        self.json_path.write_text(json.dumps(self.values), encoding="utf-8")
        configuration = self.settings_type()
        from scripts import run_server

        with (
            patch.object(run_server, "settings", configuration),
            patch.object(run_server, "running_runtime", return_value=nullcontext()),
            patch.object(run_server, "initialize_database", return_value=configuration),
            patch.object(run_server, "run_compose"),
            patch.object(run_server.subprocess, "run"),
            patch.object(run_server, "QdrantClient"),
            patch.object(run_server.uvicorn, "run") as launch,
        ):
            run_server.main()
        self.assertEqual(launch.call_args.kwargs["host"], "localhost")
        self.assertEqual(launch.call_args.kwargs["port"], 8123)
        self.assertEqual(launch.call_args.kwargs["reload"], self.values["server_reload"])

    def test_missing_ui_build_stops_the_server_before_launching(self) -> None:
        """UI 빌드 결과가 없으면 서버를 시작하지 않고 빌드 안내로 종료한다."""
        self.values["server_url"] = "http://localhost:8123"
        self.values["ui_export_directory"] = str(Path(self.json_path.parent) / "missing-ui")
        self.json_path.write_text(json.dumps(self.values), encoding="utf-8")
        configuration = self.settings_type()
        from scripts import run_server

        with (
            patch.object(run_server, "settings", configuration),
            patch.object(run_server, "running_runtime", return_value=nullcontext()),
            patch.object(run_server, "initialize_database", return_value=configuration),
            patch.object(run_server, "run_compose"),
            patch.object(run_server.subprocess, "run"),
            patch.object(run_server, "QdrantClient"),
            patch.object(run_server.uvicorn, "run") as launch,
        ):
            with self.assertRaises(SystemExit) as raised:
                run_server.main()
        self.assertIn("npm run build", str(raised.exception))
        launch.assert_not_called()

    def test_runtime_settings_are_required_and_resolve_project_paths(self) -> None:
        """독립 런타임의 실행값은 JSON에서 검증하고 보관 경로를 프로젝트 기준으로 읽는다."""
        for field in (
            "runtime_distribution", "runtime_wsl_executable", "runtime_docker_host",
            "runtime_install_directory", "runtime_download_directory", "runtime_backup_directory",
            "runtime_rootfs_url", "runtime_rootfs_checksum_url", "runtime_docker_repository_url",
            "runtime_start_timeout", "runtime_install_timeout", "runtime_compose_timeout", "runtime_shutdown_timeout",
        ):
            with self.subTest(field=field):
                values = {key: value for key, value in self.values.items() if key != field}
                self.json_path.write_text(json.dumps(values), encoding="utf-8")
                with self.assertRaises(ValidationError):
                    self.settings_type()
        self.json_path.write_text(json.dumps(self.values), encoding="utf-8")
        configuration = self.settings_type()
        for field in ("runtime_install_directory", "runtime_download_directory", "runtime_backup_directory"):
            self.assertEqual(Path(getattr(configuration, field)), PROJECT_ROOT / self.values[field])
        self.assertEqual(configuration.runtime_command, [
            self.values["runtime_wsl_executable"], "--distribution", self.values["runtime_distribution"],
            "--user", "root", "--exec",
        ])
        for field in ("runtime_rootfs_url", "runtime_rootfs_checksum_url", "runtime_docker_repository_url"):
            with self.subTest(field=field), self.assertRaises(ValidationError):
                self.settings_type(**{field: "https://user:private-key@runtime.invalid"})
        for address in ("tcp://runtime.invalid", "tcp://user:private-key@runtime.invalid", "unix:///socket?key=private-key"):
            with self.subTest(address=address), self.assertRaises(ValidationError) as raised:
                self.settings_type(runtime_docker_host=address)
            self.assertNotIn("private-key", str(raised.exception))

    def test_document_import_paths_are_required_and_resolve_from_project(self) -> None:
        """문서 가져오기 경로를 프로젝트 기준으로 읽고 누락·빈 값을 기본값으로 숨기지 않는다."""
        fields = (
            "document_source_directory", "document_markdown_directory",
            "document_jsonl_directory", "document_exports_manifest",
        )
        for field in fields:
            with self.subTest(field=field):
                value = f"test-documents/{field}"
                configuration = self.settings_type(**{field: value})
                self.assertEqual(Path(getattr(configuration, field)), PROJECT_ROOT / value)
                with self.assertRaises(ValidationError):
                    self.settings_type(**{field: ""})
                values = {key: value for key, value in self.values.items() if key != field}
                self.json_path.write_text(json.dumps(values), encoding="utf-8")
                with self.assertRaises(ValidationError):
                    self.settings_type()
                self.json_path.write_text(json.dumps(self.values), encoding="utf-8")

    def test_document_exclusions_use_the_json_list(self) -> None:
        """문서 제외 목록은 JSON에서만 읽고 목록 형식이 아니면 거부한다."""
        self.assertEqual(self.settings_type().document_excluded_directories, self.values["document_excluded_directories"])
        with self.assertRaises(ValidationError):
            self.settings_type(document_excluded_directories="not-a-list")

    def test_root_path_is_reserved_for_the_main_screen(self) -> None:
        """메인 화면만 루트를 허용하고 API·문서·상태 경로의 잘못된 형식을 거부한다."""
        self.assertEqual(self.settings_type(main_path="/").main_path, "/")
        self.assertEqual(self.settings_type(main_path="/questions").main_path, "/questions")
        for field in ("main_path", "api_prefix", "docs_path", "health_path"):
            invalid_paths = ("questions", "/questions/", "/questions?mode=auto", "/questions#answer")
            if field != "main_path":
                invalid_paths += ("/",)
            for path in invalid_paths:
                with self.subTest(field=field, path=path):
                    with self.assertRaises(ValidationError):
                        self.settings_type(**{field: path})

    def test_missing_json_value_cannot_fall_back_to_environment(self) -> None:
        """JSON 필수 주소가 빠지면 환경변수의 주소로 대신 실행하지 않는다."""
        self.values.pop("server_url")
        self.json_path.write_text(json.dumps(self.values), encoding="utf-8")
        with patch.dict(os.environ, {"SERVER_URL": "http://unused.invalid:8123"}):
            with self.assertRaises(ValidationError):
                self.settings_type()

    def test_invalid_or_missing_json_fails_explicitly(self) -> None:
        """잘못된 URL·JSON 문법과 설정 파일 누락을 기본값으로 숨기지 않는다."""
        self.values["server_url"] = "not-a-valid-url"
        self.json_path.write_text(json.dumps(self.values), encoding="utf-8")
        with self.assertRaises(ValidationError):
            self.settings_type()
        self.json_path.write_text("{invalid-json", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.settings_type()
        self.json_path.unlink()
        with self.assertRaises((OSError, ValueError)):
            self.settings_type()

    def test_json_rejects_secret_fields_without_showing_values(self) -> None:
        """JSON에 비밀 필드를 넣으면 값을 출력하지 않고 거부한다."""
        for field in (
            "database_password", "postgres_admin_password", "qdrant_api_key", "llm_api_key",
            "openai_api_key", "anthropic_api_key",
        ):
            with self.subTest(field=field):
                values = {**self.values, field: "do-not-show-this-value"}
                self.json_path.write_text(json.dumps(values), encoding="utf-8")
                with self.assertRaises(ValueError) as raised:
                    self.settings_type()
                self.assertNotIn("do-not-show-this-value", str(raised.exception))

    def test_provider_addresses_and_model_catalog_are_required(self) -> None:
        """제공자 주소와 OpenAI 호환 목록을 JSON에서 필수로 읽고 잘못된 값을 거부한다."""
        for field in ("openai_api_base_url", "anthropic_api_base_url", "openai_models"):
            with self.subTest(field=field):
                values = {key: value for key, value in self.values.items() if key != field}
                self.json_path.write_text(json.dumps(values), encoding="utf-8")
                with self.assertRaises(ValidationError):
                    self.settings_type()
        self.json_path.write_text(json.dumps(self.values), encoding="utf-8")
        for field in ("openai_api_base_url", "anthropic_api_base_url"):
            for address in ("not-a-url", "https://user:private-key@api.invalid", "https://api.invalid?key=private-key"):
                with self.subTest(field=field, address=address):
                    with self.assertRaises(ValidationError) as raised:
                        self.settings_type(**{field: address})
                    self.assertNotIn("private-key", str(raised.exception))
        for models in ({}, {"offline-model": ["unsupported-effort"]}):
            with self.subTest(models=models):
                values = {**self.values, "openai_models": models}
                self.json_path.write_text(json.dumps(values), encoding="utf-8")
                with self.assertRaises(ValidationError):
                    self.settings_type()

    def test_legacy_key_detects_provider_without_changing_json(self) -> None:
        """기존 공통 키의 접두어로 제공자를 판별하고 선택 설정은 요구하지 않는다."""
        for provider, key in (("openai", "sk-offline-openai"), ("anthropic", "sk-ant-offline-claude")):
            with self.subTest(provider=provider):
                configuration = self.settings_type(llm_api_key=key)
                self.assertEqual(set(configuration.llm_api_keys), {provider})
                self.assertEqual(configuration.llm_api_keys[provider].get_secret_value(), key)
        for field in ("llm_provider", "llm_model", "llm_api_base_url", "llm_reasoning_effort"):
            self.assertNotIn(field, self.values)

    def test_provider_keys_override_legacy_key_without_exposing_values(self) -> None:
        """두 제공자의 전용 키를 독립적으로 사용하고 같은 제공자의 기존 키보다 우선한다."""
        configuration = self.settings_type(
            llm_api_key="sk-ant-offline-legacy", openai_api_key="offline-openai-key",
            anthropic_api_key="offline-anthropic-key",
        )
        self.assertEqual(set(configuration.llm_api_keys), {"openai", "anthropic"})
        self.assertEqual(configuration.llm_api_keys["openai"].get_secret_value(), "offline-openai-key")
        self.assertEqual(configuration.llm_api_keys["anthropic"].get_secret_value(), "offline-anthropic-key")
        for key in ("sk-ant-offline-legacy", "offline-openai-key", "offline-anthropic-key"):
            self.assertNotIn(key, repr(configuration))
            self.assertNotIn(key, configuration.model_dump_json())

    def test_missing_and_unrecognized_legacy_keys_are_distinct(self) -> None:
        """키 미등록은 빈 목록으로 표현하고 제공자를 판별할 수 없는 기존 키는 명시적으로 알린다."""
        self.assertEqual(self.settings_type(llm_api_key=None).llm_api_keys, {})
        configuration = self.settings_type(llm_api_key="unrecognized-private-key")
        with self.assertRaises(ValueError) as raised:
            _ = configuration.llm_api_keys
        self.assertNotIn("unrecognized-private-key", str(raised.exception))

    def test_environment_can_change_secrets_but_not_public_values(self) -> None:
        """환경변수는 비밀값만 공급하고 공개 주소를 덮어쓰지 않는다."""
        with patch.dict(os.environ, {
            "SERVER_URL": "http://unused.invalid:8123",
            "QDRANT_URL": "http://unused.invalid:8124",
            "DATABASE_PASSWORD": "replacement-test-key",
        }):
            settings = self.settings_type()
        self.assertEqual(str(settings.server_url).rstrip("/"), self.values["server_url"].rstrip("/"))
        self.assertEqual(str(settings.qdrant_url).rstrip("/"), self.values["qdrant_url"].rstrip("/"))
        self.assertEqual(settings.database_password.get_secret_value(), "replacement-test-key")
        self.assertNotIn("replacement-test-key", repr(settings))
        self.assertNotIn("replacement-test-key", settings.model_dump_json())

    def test_database_url_preserves_reserved_password_characters(self) -> None:
        """DB 접속 문자열을 만들 때 비밀번호의 예약 문자를 올바르게 인코딩한다."""
        password = "test@/:# %?password"
        settings = self.settings_type(database_password=password)
        connection = conninfo_to_dict(settings.database_url.get_secret_value())
        self.assertEqual(connection["password"], password)
        self.assertEqual(connection["host"], self.values["postgres_host"])
        self.assertEqual(connection["port"], str(self.values["postgres_port"]))
        self.assertEqual(connection["dbname"], self.values["postgres_database"])
        self.assertEqual(connection["user"], self.values["postgres_user"])
        self.assertNotIn(password, repr(settings))
        self.assertNotIn(password, settings.model_dump_json())

    def test_database_url_requires_password(self) -> None:
        """비밀번호가 없으면 불완전한 접속 문자열을 반환하지 않는다."""
        settings = self.settings_type(database_password=None)
        with self.assertRaises(ValueError):
            _ = settings.database_url


if __name__ == "__main__":
    unittest.main()
