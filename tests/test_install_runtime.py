"""실제 다운로드나 WSL 변경 없이 런타임 설치와 이미지 검증을 확인한다."""

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import httpx

with patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}):
    from scripts import install_runtime


class RuntimeInstallationTests(unittest.TestCase):
    """체크섬 검증·기존 배포판 보존과 전용 배포판에 한정된 설치를 확인한다."""

    def setUp(self) -> None:
        """임시 설치 폴더와 실제 환경에 의존하지 않는 설정을 준비한다."""
        directory = tempfile.TemporaryDirectory(prefix="llmrag-runtime-installer-")
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.config = SimpleNamespace(
            runtime_distribution="Test-Runtime",
            runtime_install_directory=str(self.directory / "wsl"),
            runtime_download_directory=str(self.directory / "downloads"),
            runtime_rootfs_url="https://images.invalid/rootfs.wsl",
            runtime_rootfs_checksum_url="https://images.invalid/SHA256SUMS",
            runtime_docker_repository_url="https://packages.invalid/ubuntu",
            runtime_docker_host="unix:///test/docker.sock",
            runtime_wsl_executable="test-wsl.exe",
            runtime_command=["test-wsl.exe", "--distribution", "Test-Runtime", "--user", "root", "--exec"],
            runtime_start_timeout=3,
            runtime_install_timeout=30,
            runtime_shutdown_timeout=5,
            http_connect_timeout=2,
        )
        self.image = b"test WSL image bytes"
        self.requested: list[str] = []

    def image_response(self, request: httpx.Request) -> httpx.Response:
        """설정한 두 URL에만 공식 목록 형식의 모의 체크섬과 이미지 바이트를 응답한다."""
        self.requested.append(str(request.url))
        if str(request.url) == self.config.runtime_rootfs_checksum_url:
            checksum = hashlib.sha256(self.image).hexdigest()
            response = httpx.Response(200, text=f"{checksum} *rootfs.wsl\n")
        else:
            self.assertEqual(str(request.url), self.config.runtime_rootfs_url)
            response = httpx.Response(200, content=self.image)
        return response

    def test_download_uses_configured_urls_and_verifies_contents(self) -> None:
        """공식 목록과 다운로드 URL을 설정에서 읽고 검증한 이미지 파일만 게시한다."""
        client = httpx.Client(transport=httpx.MockTransport(self.image_response))
        with patch.object(install_runtime.httpx, "Client", return_value=client):
            result = install_runtime.download_runtime_image(config=self.config)
        self.assertEqual(result.read_bytes(), self.image)
        self.assertEqual(self.requested, [self.config.runtime_rootfs_checksum_url, self.config.runtime_rootfs_url])
        self.assertFalse(result.with_name(result.name + ".part").exists())

    def test_checksum_mismatch_cannot_publish_an_image(self) -> None:
        """내용이 다른 다운로드를 공식 이미지로 저장하거나 가져오지 않는다."""
        def respond(request: httpx.Request) -> httpx.Response:
            """체크섬과 실제 바이트가 일치하지 않는 다운로드를 모의한다."""
            if str(request.url) == self.config.runtime_rootfs_checksum_url:
                response = httpx.Response(200, text=f"{'0' * 64} *rootfs.wsl\n")
            else:
                response = httpx.Response(200, content=self.image)
            return response

        client = httpx.Client(transport=httpx.MockTransport(respond))
        with (
            patch.object(install_runtime.httpx, "Client", return_value=client),
            self.assertRaisesRegex(ValueError, "SHA256"),
        ):
            install_runtime.download_runtime_image(config=self.config)
        self.assertFalse((Path(self.config.runtime_download_directory) / "rootfs.wsl").exists())

    def test_cached_image_is_rechecked_without_downloading_again(self) -> None:
        """보관된 이미지도 체크섬을 확인하고 일치하면 다시 내려받지 않는다."""
        directory = Path(self.config.runtime_download_directory)
        directory.mkdir()
        (directory / "rootfs.wsl").write_bytes(self.image)
        client = httpx.Client(transport=httpx.MockTransport(self.image_response))
        with patch.object(install_runtime.httpx, "Client", return_value=client):
            result = install_runtime.download_runtime_image(config=self.config)
        self.assertEqual(result.read_bytes(), self.image)
        self.assertEqual(self.requested, [self.config.runtime_rootfs_checksum_url])

    def test_unknown_checksum_entry_is_an_explicit_failure(self) -> None:
        """공식 목록에 해당 이미지가 없으면 다른 이미지의 체크섬으로 대체하지 않는다."""
        client = httpx.Client(transport=httpx.MockTransport(
            lambda request: httpx.Response(200, text=f"{'a' * 64} *another.wsl\n"),
        ))
        with (
            patch.object(install_runtime.httpx, "Client", return_value=client),
            self.assertRaisesRegex(ValueError, "체크섬"),
        ):
            install_runtime.download_runtime_image(config=self.config)

    def test_existing_distribution_is_not_downloaded_or_imported(self) -> None:
        """설치된 전용 배포판의 파일과 등록 상태를 보존하고 Docker 준비만 수행한다."""
        def respond(command: list[str], **kwargs: object) -> subprocess.CompletedProcess:
            """기존 배포판과 systemd를 보고하는 WSL 명령을 모의한다."""
            output = b""
            if "--list" in command:
                output = "\ufeffTest-Runtime\n".encode("utf-16-le")
            elif "ps" in command:
                output = b"systemd\n"
            return subprocess.CompletedProcess(command, 0, stdout=output, stderr=b"")

        with (
            patch.object(install_runtime.subprocess, "run", side_effect=respond) as run,
            patch.object(install_runtime, "download_runtime_image") as download,
        ):
            install_runtime.install_runtime(config=self.config)
        download.assert_not_called()
        commands = [call.args[0] for call in run.call_args_list]
        self.assertFalse(any("--import" in command or "--terminate" in command for command in commands))
        installer = next(call for call in run.call_args_list if "sh" in call.args[0])
        self.assertEqual(installer.args[0][-1], self.config.runtime_docker_repository_url)
        self.assertEqual(installer.kwargs["input"], install_runtime.DOCKER_INSTALL_SCRIPT.encode("utf-8"))
        self.assertIn(self.config.runtime_docker_host, commands[-1])

    def test_new_distribution_imports_only_verified_image(self) -> None:
        """검증 함수가 반환한 파일만 설정한 이름과 경로에 WSL 2로 가져온다."""
        image = self.directory / "verified.wsl"
        image.write_bytes(self.image)

        def respond(command: list[str], **kwargs: object) -> subprocess.CompletedProcess:
            """다른 배포판만 설치된 환경과 systemd 실행 상태를 모의한다."""
            output = b"systemd\n" if "ps" in command else "Other-Runtime\n".encode("utf-16-le")
            return subprocess.CompletedProcess(command, 0, stdout=output, stderr=b"")

        with (
            patch.object(install_runtime.subprocess, "run", side_effect=respond) as run,
            patch.object(install_runtime, "download_runtime_image", return_value=image) as download,
        ):
            install_runtime.install_runtime(config=self.config)
        download.assert_called_once_with(config=self.config)
        imported = next(call.args[0] for call in run.call_args_list if "--import" in call.args[0])
        self.assertEqual(imported, [
            self.config.runtime_wsl_executable, "--import", self.config.runtime_distribution,
            self.config.runtime_install_directory, str(image), "--version", "2",
        ])

    def test_nonempty_install_directory_is_preserved(self) -> None:
        """등록되지 않은 기존 설치 폴더에 파일이 있으면 덮어쓰지 않고 실패한다."""
        directory = Path(self.config.runtime_install_directory)
        directory.mkdir()
        original = directory / "keep.txt"
        original.write_text("existing data", encoding="utf-8")
        with (
            patch.object(install_runtime.subprocess, "run", return_value=subprocess.CompletedProcess(
                [], 0, stdout="Other-Runtime\n".encode("utf-16-le"), stderr=b"",
            )),
            patch.object(install_runtime, "download_runtime_image") as download,
            self.assertRaisesRegex(ValueError, "비어 있지"),
        ):
            install_runtime.install_runtime(config=self.config)
        download.assert_not_called()
        self.assertEqual(original.read_text(encoding="utf-8"), "existing data")

    def test_systemd_transition_restarts_only_the_project_distribution(self) -> None:
        """init 전환 전에 Docker를 종료하고 다른 WSL 배포판은 중지하지 않는다."""
        def respond(command: list[str], **kwargs: object) -> subprocess.CompletedProcess:
            """설치된 전용 배포판이 이전 init을 사용하는 상황을 모의한다."""
            output = b"init\n" if "ps" in command else "Test-Runtime\n".encode("utf-16-le")
            return subprocess.CompletedProcess(command, 0, stdout=output, stderr=b"")

        with patch.object(install_runtime.subprocess, "run", side_effect=respond) as run:
            install_runtime.install_runtime(config=self.config)
        commands = [call.args[0] for call in run.call_args_list]
        self.assertIn([self.config.runtime_wsl_executable, "--terminate", self.config.runtime_distribution], commands)
        self.assertFalse(any("--shutdown" in command for command in commands))
        stopped = next(index for index, command in enumerate(commands) if command[-3:] == ["service", "docker", "stop"])
        terminated = next(index for index, command in enumerate(commands) if "--terminate" in command)
        self.assertLess(stopped, terminated)


if __name__ == "__main__":
    unittest.main()
