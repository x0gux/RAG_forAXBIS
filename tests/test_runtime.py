"""실제 WSL·DB 실행 없이 런타임 시작 순서와 비밀값 전달을 검증한다."""

from contextlib import nullcontext
import os
import subprocess
import tempfile
import unittest
from unittest.mock import MagicMock, Mock, call, patch

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {
        "DATABASE_PASSWORD": "offline-database-password",
        "POSTGRES_ADMIN_PASSWORD": "offline-admin-password",
    }, clear=True),
):
    from app.core.config import Settings
    from app.core import runtime
    from scripts import initialize_postgres, run_server


class RuntimeTests(unittest.TestCase):
    """독립 엔진 선택·WSL 유지 수명·환경변수와 실패 시 기동 중단을 확인한다."""

    def setUp(self) -> None:
        """가짜 런타임 설정과 실제 프로세스를 만들지 않는 모의를 준비한다."""
        self.enterContext(patch.dict(os.environ, {}, clear=True))
        self.config = Settings(
            _env_file=None, runtime_wsl_executable="wsl-test.exe",
            runtime_distribution="Offline-Runtime", runtime_docker_host="unix:///run/offline-docker.sock",
            postgres_host="db.invalid", postgres_port=7420, postgres_database="offline_database",
            postgres_user="offline_app", postgres_admin_user="offline_admin",
            postgres_image="postgres:offline", postgres_container_port=7421,
            database_password="offline-app-private", postgres_admin_password="offline-admin-private",
            qdrant_url="http://vectors.invalid:7610", qdrant_image="vectors:offline",
            qdrant_container_port=7611, qdrant_grpc_port=7612, qdrant_grpc_container_port=7613,
            qdrant_api_key=None,
        )
        self.keeper = MagicMock()
        self.keeper.poll.return_value = None

    def test_installed_runtime_starts_engine_and_keeps_only_its_own_process(self) -> None:
        """전용 배포판에서 엔진을 시작하고 컨텍스트 종료 시 자신이 만든 유지 프로세스만 정리한다."""
        cleanup = Mock()
        cleanup.attach_mock(self.keeper.stdin.close, "close")
        cleanup.attach_mock(self.keeper.wait, "wait")
        with (
            patch.object(runtime.subprocess, "run", side_effect=[
                subprocess.CompletedProcess([], 0, stdout="\ufeffOffline-Runtime\r\n".encode("utf-16-le")),
                subprocess.CompletedProcess([], 0),
                subprocess.CompletedProcess([], 0, stdout=b"offline-engine-id\n"),
            ]) as execute,
            patch.object(runtime.subprocess, "Popen", return_value=self.keeper) as launch,
        ):
            with runtime.running_runtime(config=self.config):
                self.keeper.terminate.assert_not_called()
        self.assertEqual(launch.call_args.args[0], [*self.config.runtime_command, "cat"])
        self.assertEqual(launch.call_args.kwargs["stdin"], subprocess.PIPE)
        self.assertEqual(execute.call_args_list[1].args[0], [*self.config.runtime_command, "systemctl", "start", "docker"])
        self.assertIn(self.config.runtime_docker_host, execute.call_args_list[2].args[0])
        self.assertEqual(cleanup.mock_calls, [call.close(), call.wait(timeout=self.config.runtime_shutdown_timeout)])
        self.keeper.terminate.assert_not_called()
        self.keeper.kill.assert_not_called()

    def test_keeper_closes_input_before_escalating_and_preserves_body_failure(self) -> None:
        """본문이 실패해도 Linux 입력부터 닫고 대기 실패 시 자신이 만든 클라이언트만 단계적으로 정리한다."""
        cleanup = Mock()
        for name, operation in (
            ("close", self.keeper.stdin.close), ("wait", self.keeper.wait),
            ("terminate", self.keeper.terminate), ("kill", self.keeper.kill),
        ):
            cleanup.attach_mock(operation, name)
        self.keeper.wait.side_effect = [
            subprocess.TimeoutExpired("offline-keeper", 1),
            subprocess.TimeoutExpired("offline-keeper", 1), 0,
        ]
        with (
            patch.object(runtime.subprocess, "run", side_effect=[
                subprocess.CompletedProcess([], 0, stdout="Offline-Runtime\n".encode("utf-16-le")),
                subprocess.CompletedProcess([], 0),
                subprocess.CompletedProcess([], 0, stdout=b"offline-engine-id\n"),
            ]),
            patch.object(runtime.subprocess, "Popen", return_value=self.keeper),
            self.assertRaisesRegex(ValueError, "offline-body-failure"),
        ):
            with runtime.running_runtime(config=self.config):
                raise ValueError("offline-body-failure")
        self.assertEqual(cleanup.mock_calls, [
            call.close(), call.wait(timeout=self.config.runtime_shutdown_timeout), call.terminate(),
            call.wait(timeout=self.config.runtime_shutdown_timeout), call.kill(), call.wait(),
        ])

    def test_missing_distribution_fails_without_launching_or_modifying_another_engine(self) -> None:
        """전용 배포판이 없으면 설치 안내로 실패하고 기존 Docker Desktop을 시작하지 않는다."""
        with (
            patch.object(runtime.subprocess, "run", return_value=subprocess.CompletedProcess(
                [], 0, stdout="unrelated-runtime\r\n".encode("utf-16-le"),
            )),
            patch.object(runtime.subprocess, "Popen") as launch,
            self.assertRaisesRegex(RuntimeError, "install_runtime"),
        ):
            with runtime.running_runtime(config=self.config):
                self.fail("설치되지 않은 런타임을 정상 처리했습니다.")
        launch.assert_not_called()

    def test_engine_start_failure_cleans_up_and_hides_process_output(self) -> None:
        """엔진 시작 실패 시 유지 프로세스를 정리하고 하위 프로세스 원문을 오류에 노출하지 않는다."""
        with (
            patch.object(runtime.subprocess, "run", side_effect=[
                subprocess.CompletedProcess([], 0, stdout="Offline-Runtime\n".encode("utf-16-le")),
                subprocess.CalledProcessError(1, ["systemctl"], stderr=b"private-process-output"),
            ]),
            patch.object(runtime.subprocess, "Popen", return_value=self.keeper),
            self.assertRaises(RuntimeError) as raised,
        ):
            with runtime.running_runtime(config=self.config):
                self.fail("실패한 엔진으로 다음 작업을 진행했습니다.")
        self.assertNotIn("private-process-output", str(raised.exception))
        self.keeper.stdin.close.assert_called_once()
        self.keeper.terminate.assert_not_called()

    def test_unready_engine_has_a_bounded_wait_and_cleans_up(self) -> None:
        """엔진이 준비되지 않으면 제한 시간 뒤 실패하고 유지 프로세스를 남기지 않는다."""
        config = self.config.model_copy(update={"runtime_start_timeout": 1})
        with (
            patch.object(runtime.subprocess, "run", side_effect=[
                subprocess.CompletedProcess([], 0, stdout="Offline-Runtime\n".encode("utf-16-le")),
                subprocess.CompletedProcess([], 0),
                subprocess.CompletedProcess([], 1, stdout=b""),
            ]),
            patch.object(runtime.subprocess, "Popen", return_value=self.keeper),
            patch.object(runtime.time, "monotonic", side_effect=[0, 0, 0, 2]),
            patch.object(runtime.time, "sleep"),
            self.assertRaisesRegex(RuntimeError, "제한 시간"),
        ):
            with runtime.running_runtime(config=config):
                self.fail("준비되지 않은 엔진을 정상 처리했습니다.")
        self.keeper.stdin.close.assert_called_once()
        self.keeper.terminate.assert_not_called()

    def test_compose_passes_secrets_through_environment_and_targets_the_runtime(self) -> None:
        """Docker 명령 인자에는 비밀값을 넣지 않고 WSL 환경 전달과 독립 소켓을 사용한다."""
        config = self.config.model_copy(update={"qdrant_api_key": self.config.database_password})
        with (
            patch.dict(os.environ, {"WSLENV": "EXISTING/u:POSTGRES_PORT/w"}),
            patch.object(runtime.subprocess, "run", side_effect=[
                subprocess.CompletedProcess([], 0, stdout="/mnt/offline/project\n"),
                subprocess.CompletedProcess([], 0),
            ]) as execute,
        ):
            runtime.run_compose(["up", "-d", "postgres", "qdrant"], config=config)
        arguments = execute.call_args.args[0]
        environment = execute.call_args.kwargs["env"]
        self.assertEqual(arguments[:len(config.runtime_command)], config.runtime_command)
        self.assertIn(config.runtime_docker_host, arguments)
        self.assertIn("/mnt/offline/project/compose.yaml", arguments)
        self.assertEqual(environment["POSTGRES_ADMIN_PASSWORD"], "offline-admin-private")
        self.assertEqual(environment["QDRANT__SERVICE__API_KEY"], "offline-app-private")
        self.assertEqual(environment["QDRANT_PORT"], "7610")
        self.assertEqual(environment["POSTGRES_PORT"], "7420")
        self.assertIn("POSTGRES_ADMIN_PASSWORD/u", environment["WSLENV"].split(":"))
        self.assertIn("EXISTING/u", environment["WSLENV"].split(":"))
        self.assertNotIn("POSTGRES_PORT/w", environment["WSLENV"].split(":"))
        self.assertNotIn("offline-admin-private", " ".join(arguments))
        self.assertNotIn("offline-app-private", " ".join(arguments))

    def test_missing_qdrant_key_does_not_inherit_ambient_credentials(self) -> None:
        """인증을 설정하지 않은 Qdrant에는 외부 환경의 다른 키를 전달하지 않는다."""
        with (
            patch.dict(os.environ, {"QDRANT__SERVICE__API_KEY": "ambient-private-key", "WSLENV": "QDRANT__SERVICE__API_KEY/u"}),
            patch.object(runtime.subprocess, "run", side_effect=[
                subprocess.CompletedProcess([], 0, stdout="/mnt/offline/project\n"),
                subprocess.CompletedProcess([], 0),
            ]) as execute,
        ):
            runtime.run_compose(["ps"], config=self.config)
        environment = execute.call_args.kwargs["env"]
        self.assertNotIn("QDRANT__SERVICE__API_KEY", environment)
        self.assertNotIn("QDRANT__SERVICE__API_KEY/u", environment["WSLENV"])

    def test_compose_error_does_not_expose_credentials(self) -> None:
        """Compose 실패의 표준 출력과 환경 비밀값을 상위 오류에서 숨긴다."""
        with (
            patch.object(runtime.subprocess, "run", side_effect=[
                subprocess.CompletedProcess([], 0, stdout="/mnt/offline/project\n"),
                subprocess.CalledProcessError(1, ["compose"], output=b"offline-admin-private"),
            ]),
            self.assertRaises(RuntimeError) as raised,
        ):
            runtime.run_compose(["up", "-d"], config=self.config)
        self.assertNotIn("offline-admin-private", str(raised.exception))
        self.assertTrue(raised.exception.__suppress_context__)

    def test_server_starts_after_runtime_database_migration_and_search_checks(self) -> None:
        """런타임·DB·테이블·검색 연결이 준비된 순서 뒤에만 웹 서버를 시작한다."""
        calls = Mock()
        runtime_context = MagicMock()
        runtime_factory = Mock(return_value=runtime_context)
        database = Mock(return_value=self.config)
        compose = Mock()
        migration = Mock()
        search = MagicMock()
        search_factory = Mock(return_value=search)
        serve = Mock()
        for name, operation in (
            ("runtime", runtime_factory), ("database", database), ("compose", compose),
            ("migration", migration), ("search", search_factory), ("serve", serve),
        ):
            calls.attach_mock(operation, name)
        calls.attach_mock(search.get_collections, "search_ready")
        # UI 빌드 결과는 실제 폴더로 준비 상태만 충족한다.
        with tempfile.TemporaryDirectory(prefix="llmrag-runtime-ui-") as ui_directory:
            self.config.ui_export_directory = ui_directory
            with (
                patch.object(run_server, "settings", self.config),
                patch.object(run_server, "running_runtime", runtime_factory),
                patch.object(run_server, "initialize_database", database),
                patch.object(run_server, "run_compose", compose),
                patch.object(run_server.subprocess, "run", migration),
                patch.object(run_server, "QdrantClient", search_factory),
                patch.object(run_server.uvicorn, "run", serve),
            ):
                run_server.main()
        names = [call[0] for call in calls.mock_calls]
        order = [names.index(name) for name in (
            "runtime", "database", "compose", "migration", "search", "search_ready", "serve",
        )]
        self.assertEqual(order, sorted(order))
        runtime_context.__exit__.assert_called_once()
        migration.assert_called_once_with(
            [self.config.python_executable, "-m", "scripts.initialize_manuals"],
            cwd=run_server.PROJECT_ROOT, check=True,
        )

    def test_failed_database_prevents_web_server_start(self) -> None:
        """DB 준비 실패를 무시하지 않고 웹 서버 실행을 중단한다."""
        with (
            patch.object(run_server, "settings", self.config),
            patch.object(run_server, "running_runtime", return_value=nullcontext()),
            patch.object(run_server, "initialize_database", side_effect=RuntimeError("offline-start-failure")),
            patch.object(run_server.uvicorn, "run") as serve,
            self.assertRaisesRegex(SystemExit, "offline-start-failure"),
        ):
            run_server.main()
        serve.assert_not_called()

    def test_database_initialization_preserves_existing_credentials(self) -> None:
        """등록된 비밀번호와 앱 계정을 유지하고 같은 설정으로 연결을 검증한다."""
        admin = MagicMock()
        admin.__enter__.return_value = admin
        admin.execute.return_value.fetchone.side_effect = [(1,), ("offline_app",)]
        app = MagicMock()
        app.__enter__.return_value = app
        app.execute.return_value.fetchone.return_value = (
            "offline_database", "offline_app", False, False, False, False,
        )
        with (
            patch.object(initialize_postgres, "run_compose") as compose,
            patch.object(initialize_postgres.psycopg, "connect", side_effect=[admin, app]),
            patch.object(initialize_postgres, "set_key") as set_key,
        ):
            result = initialize_postgres.initialize_database(config=self.config)
        self.assertIs(result, self.config)
        self.assertEqual(result.database_password.get_secret_value(), "offline-app-private")
        set_key.assert_not_called()
        compose.assert_called_once()

    def test_new_credentials_reach_the_same_process_before_server_import(self) -> None:
        """최초 생성한 인증값이 같은 프로세스의 API에서도 보이도록 공통 설정에 반영한다."""
        config = self.config.model_copy(update={"database_password": None, "postgres_admin_password": None})
        admin = MagicMock()
        admin.__enter__.return_value = admin
        admin.execute.return_value.fetchone.side_effect = [None, ("offline_app",)]
        app = MagicMock()
        app.__enter__.return_value = app
        app.execute.return_value.fetchone.return_value = (
            "offline_database", "offline_app", False, False, False, False,
        )
        with (
            patch.object(initialize_postgres, "run_compose"),
            patch.object(initialize_postgres.psycopg, "connect", side_effect=[admin, app]),
            patch.object(initialize_postgres.secrets, "token_urlsafe", side_effect=["generated-app-private", "generated-admin-private"]),
            patch.object(initialize_postgres, "set_key") as set_key,
        ):
            result = initialize_postgres.initialize_database(config=config)
        self.assertIs(result, config)
        self.assertEqual(config.database_password.get_secret_value(), "generated-app-private")
        self.assertEqual(config.postgres_admin_password.get_secret_value(), "generated-admin-private")
        self.assertEqual(set_key.call_count, 2)


if __name__ == "__main__":
    unittest.main()
