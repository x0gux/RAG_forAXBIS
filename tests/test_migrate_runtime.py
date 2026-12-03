"""실제 컨테이너나 비밀값 없이 DB 이전의 백업 무결성·덮어쓰기 방지·롤백을 검증한다."""

import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import nullcontext
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {
        "DATABASE_PASSWORD": "offline-migration-key", "POSTGRES_ADMIN_PASSWORD": "offline-admin-key",
        "QDRANT_API_KEY": "", "LLM_API_KEY": "", "OPENAI_API_KEY": "", "ANTHROPIC_API_KEY": "",
    }),
):
    from app.core.config import Settings
    from scripts import migrate_runtime as migration


STATE = {
    "postgres": {"public.example": {"rows": 2, "sha256": "sql-digest"}},
    "qdrant": {"version": "offline-version", "collections": {
        "example": {"points": 2, "sha256": "vector-digest", "config": {"params": {"vectors": {"size": 2}}}},
    }, "aliases": []},
}


class RuntimeMigrationTests(unittest.TestCase):
    """이전 대상만 중지하고 검증 실패나 빈 볼륨 조건 위반 시 원본을 복구하는지 확인한다."""

    def setUp(self) -> None:
        """임시 백업 경로와 Docker 명령을 모의 처리하는 독립 실행 상태를 준비한다."""
        temporary = tempfile.TemporaryDirectory(prefix="llmrag-migration-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.config = Settings(
            _env_file=None, database_password="offline-migration-key", postgres_admin_password="offline-admin-key",
            qdrant_api_key=None, llm_api_key=None, openai_api_key=None, anthropic_api_key=None,
            runtime_source_docker_executable="fake-docker", runtime_source_docker_context="source-test",
            runtime_source_postgres_container="source-sql", runtime_source_qdrant_container="source-vector",
            runtime_backup_directory=str(self.root), runtime_wsl_executable="fake-wsl", runtime_distribution="test-runtime",
        )
        self.calls = []
        self.target_empty = True
        self.target_read_error = False
        self.target_engine = "target-engine"
        self.shutdown_states = {
            "postgres": {"exit_code": 0, "running": False, "oom_killed": False},
            "qdrant": {"exit_code": 0, "running": False, "oom_killed": False},
        }
        self.layers = ["sha256:offline-layer"]
        self.run = self.enterContext(patch.object(migration.subprocess, "run", side_effect=self.run_command))
        self.runtime = self.enterContext(patch.object(migration, "running_runtime", return_value=nullcontext()))
        self.compose = self.enterContext(patch.object(migration, "run_compose"))
        self.fingerprint = self.enterContext(patch.object(migration, "database_fingerprint", return_value=STATE))

    def run_command(self, arguments: list[str], **options: object) -> subprocess.CompletedProcess:
        """Docker의 공개 메타데이터와 바이너리 스트림만 모의 처리하고 실행 명령을 기록한다."""
        self.calls.append(arguments)
        output = ""
        code = 0
        if "info" in arguments:
            output = "source-engine" if arguments[0] == "fake-docker" else self.target_engine
        elif "wslpath" in arguments:
            output = "/fake/backup"
        elif "inspect" in arguments and "image" in arguments:
            output = json.dumps(self.layers)
        elif "inspect" in arguments:
            if '"exit_code"' in arguments[arguments.index("--format") + 1]:
                service = "postgres" if arguments[-1] == "source-sql" else "qdrant"
                output = json.dumps(self.shutdown_states[service])
            else:
                sql_service = arguments[-1] == "source-sql"
                output = json.dumps({
                    "name": arguments[-1], "image": "sha256:offline-image", "tag": "offline:tag", "running": True,
                    "mounts": [{"Type": "volume", "Name": "original-sql" if sql_service else "original-vector",
                                "Destination": "/var/lib/postgresql" if sql_service else "/qdrant/storage"}],
                    "unexpected-secret": "must-never-appear-in-manifest",
                })
        elif "save" in arguments:
            Path(arguments[arguments.index("--output") + 1]).write_bytes(b"offline-image-archive")
        elif "run" in arguments and arguments[0] == "fake-docker":
            options["stdout"].write(b"offline-volume-archive")
        elif "run" in arguments and "sh" in arguments:
            code = 2 if self.target_read_error else (0 if self.target_empty else 1)
        return subprocess.CompletedProcess(arguments, code, output, "")

    def make_backup(self) -> Path:
        """복원 테스트가 사용할 정상 백업을 만들고 준비 중 명령 기록을 분리한다."""
        directory = migration.backup_source(config=self.config)
        self.calls.clear()
        self.fingerprint.reset_mock()
        return directory

    def test_backup_preserves_numeric_owners_without_exporting_environment(self) -> None:
        """원본 두 DB만 중지하고 읽기 전용 볼륨을 바이너리 백업하며 환경 비밀값은 제외한다."""
        directory = migration.backup_source(config=self.config)
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["data"], STATE)
        self.assertEqual(manifest["containers"]["postgres"]["volume"], "original-sql")
        self.assertNotIn("must-never-appear", json.dumps(manifest))
        self.assertNotIn("offline-migration-key", json.dumps(manifest))
        for filename in migration.BACKUP_FILES:
            self.assertEqual(manifest["files"][filename], migration.file_digest(directory / filename))
        stops = [arguments for arguments in self.calls if "stop" in arguments]
        self.assertEqual(len(stops), 1)
        self.assertEqual(stops[0][-2:], ["source-sql", "source-vector"])
        self.assertEqual(next(arguments for arguments in self.calls if "start" in arguments)[-2:], ["source-sql", "source-vector"])
        archives = [arguments for arguments in self.calls if "run" in arguments]
        self.assertEqual(len(archives), 2)
        for arguments in archives:
            self.assertIn("--numeric-owner", arguments)
            self.assertTrue(any("readonly" in value for value in arguments))
            self.assertEqual(arguments[arguments.index("--network") + 1], "none")
        inspections = [arguments[arguments.index("--format") + 1] for arguments in self.calls if "inspect" in arguments]
        self.assertTrue(all("Env" not in template for template in inspections))

    def test_abnormal_source_shutdown_restarts_original_and_refuses_backup(self) -> None:
        """원본 DB가 강제 종료됐으면 불완전한 콜드 백업을 남기지 않고 원본을 다시 시작한다."""
        self.shutdown_states["postgres"]["exit_code"] = 137
        with self.assertRaisesRegex(RuntimeError, "정상 종료"):
            migration.backup_source(config=self.config)
        self.assertTrue(any("start" in arguments for arguments in self.calls))
        self.assertFalse(any("save" in arguments for arguments in self.calls))
        self.assertFalse(list(self.root.glob("*/manifest.json")))

    def test_qdrant_graceful_sigterm_exit_is_accepted(self) -> None:
        """Qdrant 래퍼의 정상 SIGTERM 종료 코드 143은 정지·OOM 여부 확인 후 허용한다."""
        self.shutdown_states["qdrant"]["exit_code"] = 143
        directory = migration.backup_source(config=self.config)
        self.assertTrue((directory / "manifest.json").exists())
        self.assertEqual(len([arguments for arguments in self.calls if "run" in arguments]), 2)
        self.assertTrue(any("start" in arguments for arguments in self.calls))

    def test_qdrant_sigterm_does_not_hide_oom_running_or_forced_shutdown(self) -> None:
        """Qdrant의 143 허용이 OOM·실행 중 상태·강제 종료까지 허용하지 않도록 한다."""
        for index, changed in enumerate(({"oom_killed": True}, {"running": True}, {"exit_code": 137})):
            self.calls.clear()
            self.shutdown_states["qdrant"] = {"exit_code": 143, "running": False, "oom_killed": False, **changed}
            with (
                # 반복마다 다른 백업 디렉터리 이름을 쓰도록 시계를 고정한다. Windows 시계 해상도가
                # 거칠어 모의 처리가 같은 틱 안에 끝나면 같은 이름 충돌로 불안정해진다.
                patch.object(migration, "datetime") as fake_clock,
                self.subTest(changed=changed),
                self.assertRaisesRegex(RuntimeError, "정상 종료"),
            ):
                fake_clock.now.return_value = datetime(2026, 12, 3, 0, 0, 0, index + 1, tzinfo=timezone.utc)
                migration.backup_source(config=self.config)
            self.assertFalse(any("save" in arguments for arguments in self.calls))
            self.assertTrue(any("start" in arguments for arguments in self.calls))

    def test_postgres_still_requires_exit_zero(self) -> None:
        """PostgreSQL에는 Qdrant 전용 종료 코드 예외를 적용하지 않는다."""
        self.shutdown_states["postgres"]["exit_code"] = 143
        with self.assertRaisesRegex(RuntimeError, "정상 종료"):
            migration.backup_source(config=self.config)
        self.assertFalse(any("save" in arguments for arguments in self.calls))

    def test_modified_backup_is_rejected_before_any_docker_operation(self) -> None:
        """백업 바이트가 변경되면 대상 볼륨 생성이나 원본 중지를 실행하지 않는다."""
        directory = self.make_backup()
        (directory / "postgres-volume.tar").write_bytes(b"tampered")
        with self.assertRaisesRegex(RuntimeError, "SHA256"):
            migration.restore_backup(directory, config=self.config)
        self.assertEqual(self.calls, [])
        self.compose.assert_not_called()

    def test_existing_target_data_is_not_overwritten_and_source_is_restarted(self) -> None:
        """대상 볼륨이 비어 있지 않으면 tar 복원 없이 중단하고 원본 서비스를 복구한다."""
        directory = self.make_backup()
        self.target_empty = False
        with self.assertRaisesRegex(RuntimeError, "비어 있지"):
            migration.restore_backup(directory, config=self.config)
        self.assertFalse(any("-xpf" in arguments for arguments in self.calls))
        self.assertTrue(any(arguments[-2:] == ["source-sql", "source-vector"] and "start" in arguments for arguments in self.calls))
        self.assertFalse(any("rm" in arguments or "prune" in arguments for arguments in self.calls))
        self.compose.assert_not_called()

    def test_restore_checks_layers_and_contents_before_reporting_success(self) -> None:
        """이미지 저장소 ID 대신 Linux 레이어와 SQL·벡터 지문이 같을 때만 이전을 완료한다."""
        directory = self.make_backup()
        migration.restore_backup(directory, config=self.config)
        result = json.loads((directory / "migration-result.json").read_text(encoding="utf-8"))
        self.assertTrue(result["verified"])
        self.assertEqual(result["target_engine"], "target-engine")
        self.assertEqual(result["data"], STATE)
        self.assertEqual(len([arguments for arguments in self.calls if "-xpf" in arguments]), 2)
        self.assertFalse(any("start" in arguments for arguments in self.calls))
        self.assertEqual(self.compose.call_args.args[0][-2:], ["postgres", "qdrant"])
        self.assertIn("--wait", self.compose.call_args.args[0])

    def test_target_read_error_cannot_be_treated_as_an_empty_volume(self) -> None:
        """대상 파일 조회가 실패하면 빈 볼륨으로 오인해 덮어쓰지 않고 원본을 복구한다."""
        directory = self.make_backup()
        self.target_read_error = True
        with self.assertRaisesRegex(RuntimeError, "내용을 확인하지"):
            migration.restore_backup(directory, config=self.config)
        self.assertFalse(any("-xpf" in arguments for arguments in self.calls))
        self.assertTrue(any("start" in arguments for arguments in self.calls))

    def test_changed_image_setting_is_rejected_before_stopping_source(self) -> None:
        """백업 이후 DB 이미지 설정이 바뀌면 다른 버전으로 데이터를 기동하지 않는다."""
        directory = self.make_backup()
        config = self.config.model_copy(update={"postgres_image": "offline-other-version"})
        with self.assertRaisesRegex(RuntimeError, "이미지와 현재 설정"):
            migration.restore_backup(directory, config=config)
        self.assertEqual(self.calls, [])

    def test_data_mismatch_stops_target_and_rolls_back_to_source(self) -> None:
        """복원 데이터가 원본과 다르면 성공 파일을 쓰지 않고 대상 중지 후 원본을 시작한다."""
        directory = self.make_backup()
        self.fingerprint.side_effect = [STATE, {**STATE, "postgres": {}}]
        with self.assertRaisesRegex(RuntimeError, "일치하지"):
            migration.restore_backup(directory, config=self.config)
        self.assertEqual([call.args[0][0] for call in self.compose.call_args_list], ["up", "stop"])
        self.assertTrue(any("start" in arguments for arguments in self.calls))
        self.assertFalse((directory / "migration-result.json").exists())

    def test_source_and_target_engine_must_be_distinct(self) -> None:
        """같은 Docker Engine을 가리키면 볼륨을 건드리지 않고 원본을 복구한다."""
        directory = self.make_backup()
        self.target_engine = "source-engine"
        with self.assertRaisesRegex(RuntimeError, "Engine이 같아"):
            migration.restore_backup(directory, config=self.config)
        self.assertFalse(any("volume" in arguments for arguments in self.calls))
        self.assertTrue(any("start" in arguments for arguments in self.calls))

    def test_backup_only_can_leave_source_stopped_for_immediate_restore(self) -> None:
        """전체 이전 흐름은 백업 성공 직후 원본을 다시 시작하지 않고 복원 단계로 넘긴다."""
        directory = migration.backup_source(restart_source=False, config=self.config)
        self.assertTrue((directory / "manifest.json").exists())
        self.assertFalse(any("start" in arguments for arguments in self.calls))


class DatabaseFingerprintTests(unittest.TestCase):
    """실제 SQL 행과 모든 벡터·payload가 비교 지문에 포함되는지 확인한다."""

    def test_fingerprint_reads_payload_and_vectors_without_returning_their_contents(self) -> None:
        """지문은 원문을 제외하고 개수·해시만 반환하며 벡터 조회를 생략하지 않는다."""
        config = Settings(_env_file=None, database_password="offline-key", qdrant_api_key=None,
                          qdrant_url="https://vector.invalid", llm_api_key=None, openai_api_key=None, anthropic_api_key=None)
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.execute.return_value.fetchall.return_value = [("public", "example")]
        cursor = MagicMock()
        cursor.__enter__.return_value = cursor
        cursor.__iter__.return_value = iter([('{"id": 1, "text": "private-document"}',)])
        connection.cursor.return_value = cursor
        requests = []

        def respond(request: httpx.Request) -> httpx.Response:
            """읽기 API의 공개 구조만 모의 처리하고 포인트 조회 옵션을 기록한다."""
            requests.append(request)
            if request.url.path == "/":
                body = {"version": "offline-version"}
            elif request.url.path == "/collections":
                body = {"result": {"collections": [{"name": "example"}]}}
            elif request.url.path == "/collections/example":
                body = {"result": {"config": {"params": {"vectors": {"size": 2}}}}}
            elif request.url.path.endswith("/scroll"):
                body = {"result": {"points": [{"id": "P1", "payload": {"manual": "private-document"}, "vector": [0.1, 0.2]}], "next_page_offset": None}}
            else:
                body = {"result": {"aliases": []}}
            return httpx.Response(200, json=body)

        client = httpx.Client(base_url="https://vector.invalid", transport=httpx.MockTransport(respond))
        with (
            patch.object(migration.psycopg, "connect", return_value=connection) as connect,
            patch.object(migration.httpx, "Client", return_value=client),
        ):
            state = migration.database_fingerprint(config=config)
        self.assertEqual(state["postgres"]["public.example"]["rows"], 1)
        self.assertEqual(state["qdrant"]["collections"]["example"]["points"], 1)
        self.assertNotIn("private-document", json.dumps(state))
        self.assertIn("default_transaction_read_only=on", connect.call_args.kwargs["options"])
        body = json.loads(next(request.content for request in requests if request.url.path.endswith("/scroll")))
        self.assertTrue(body["with_payload"])
        self.assertTrue(body["with_vector"])
        expected = hashlib.sha256(b'{"id":"P1","payload":{"manual":"private-document"},"vector":[0.1,0.2]}\n').hexdigest()
        self.assertEqual(state["qdrant"]["collections"]["example"]["sha256"], expected)


if __name__ == "__main__":
    unittest.main()
