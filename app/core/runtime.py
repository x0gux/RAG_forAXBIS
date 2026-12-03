"""전용 WSL Docker Engine을 유지하고 공통 설정으로 DB 컨테이너를 실행한다."""

import os
import subprocess
import time
from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import urlsplit

from app.core.config import PROJECT_ROOT, Settings, settings


@contextmanager
def running_runtime(*, config: Settings = settings) -> Iterator[None]:
    """설치된 전용 런타임과 Docker를 시작하고 호출하는 서버가 실행되는 동안 WSL을 유지한다."""
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        result = subprocess.run(
            [config.runtime_wsl_executable, "--list", "--quiet"],
            check=True, capture_output=True, timeout=config.runtime_start_timeout,
            creationflags=creationflags,
        )
    except (OSError, subprocess.SubprocessError):
        raise RuntimeError("WSL을 실행하지 못했습니다. WSL 설치 상태를 확인해 주세요.") from None
    distributions = result.stdout.decode("utf-16-le").lstrip("\ufeff").replace("\x00", "").splitlines()
    if config.runtime_distribution not in distributions:
        raise RuntimeError(
            "프로젝트 전용 런타임이 없습니다. 지정 가상환경에서 python -m scripts.install_runtime을 실행해 주세요."
        )

    keeper = subprocess.Popen(
        [*config.runtime_command, "cat"],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    try:
        try:
            subprocess.run(
                [*config.runtime_command, "systemctl", "start", "docker"],
                check=True, capture_output=True, timeout=config.runtime_start_timeout,
                creationflags=creationflags,
            )
            deadline = time.monotonic() + config.runtime_start_timeout
            ready = False
            while not ready and time.monotonic() < deadline:
                try:
                    result = subprocess.run(
                        [*config.runtime_command, "docker", "--host", config.runtime_docker_host, "info", "--format", "{{.ID}}"],
                        capture_output=True, timeout=min(5, max(0.1, deadline - time.monotonic())),
                        creationflags=creationflags,
                    )
                    ready = result.returncode == 0 and bool(result.stdout.strip())
                except subprocess.TimeoutExpired:
                    ready = False
                if not ready:
                    if keeper.poll() is not None:
                        raise RuntimeError("WSL 런타임 유지 프로세스가 종료되었습니다.")
                    time.sleep(1)
            if not ready:
                raise RuntimeError("전용 Docker Engine이 제한 시간 안에 준비되지 않았습니다.")
        except (OSError, subprocess.SubprocessError):
            raise RuntimeError("전용 Docker Engine을 시작하지 못했습니다. 런타임 설치 상태를 확인해 주세요.") from None
        yield
    finally:
        # 부모가 입력을 닫으면 Linux cat도 EOF를 받아 종료되므로 WSL 안에 유지 프로세스를 남기지 않는다.
        keeper.stdin.close()
        try:
            keeper.wait(timeout=config.runtime_shutdown_timeout)
        except subprocess.TimeoutExpired:
            # 응답하지 않는 경우에도 이 호출이 만든 Windows 클라이언트만 정리한다.
            keeper.terminate()
            try:
                keeper.wait(timeout=config.runtime_shutdown_timeout)
            except subprocess.TimeoutExpired:
                keeper.kill()
                keeper.wait()


def run_compose(arguments: list[str], *, config: Settings = settings) -> None:
    """JSON의 접속 설정과 비밀 환경변수를 전용 Linux Engine에 전달해 Compose 작업을 수행한다."""
    if config.postgres_admin_password is None:
        raise RuntimeError("PostgreSQL 관리자 비밀번호를 초기화해 주세요.")
    qdrant = urlsplit(str(config.qdrant_url))
    postgres_host = config.postgres_host
    if ":" in postgres_host:
        postgres_host = f"[{postgres_host}]"
    qdrant_host = qdrant.hostname
    if ":" in qdrant_host:
        qdrant_host = f"[{qdrant_host}]"
    variables = {
        "POSTGRES_IMAGE": config.postgres_image,
        "POSTGRES_HOST": postgres_host,
        "POSTGRES_PORT": str(config.postgres_port),
        "POSTGRES_CONTAINER_PORT": str(config.postgres_container_port),
        "POSTGRES_DATABASE": config.postgres_database,
        "POSTGRES_ADMIN_USER": config.postgres_admin_user,
        "POSTGRES_ADMIN_PASSWORD": config.postgres_admin_password.get_secret_value(),
        "QDRANT_IMAGE": config.qdrant_image,
        "QDRANT_HOST": qdrant_host,
        "QDRANT_PORT": str(config.qdrant_url.port),
        "QDRANT_CONTAINER_PORT": str(config.qdrant_container_port),
        "QDRANT_GRPC_PORT": str(config.qdrant_grpc_port),
        "QDRANT_GRPC_CONTAINER_PORT": str(config.qdrant_grpc_container_port),
    }
    environment = os.environ.copy()
    environment.pop("QDRANT__SERVICE__API_KEY", None)
    if config.qdrant_api_key is not None:
        variables["QDRANT__SERVICE__API_KEY"] = config.qdrant_api_key.get_secret_value()
    environment.update(variables)
    forwarded = [
        item for item in environment.get("WSLENV", "").split(":")
        if item and item.split("/", 1)[0] not in variables and item.split("/", 1)[0] != "QDRANT__SERVICE__API_KEY"
    ]
    # WSLENV에는 변수 이름만 쓰며 실제 비밀번호는 프로세스 환경으로만 전달한다.
    environment["WSLENV"] = ":".join([*forwarded, *(f"{name}/u" for name in variables)])
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        result = subprocess.run(
            [*config.runtime_command, "wslpath", "-a", str(PROJECT_ROOT)],
            check=True, capture_output=True, encoding="utf-8",
            timeout=config.runtime_start_timeout, creationflags=creationflags,
        )
        project_directory = result.stdout.strip()
        subprocess.run(
            [
                *config.runtime_command, "docker", "--host", config.runtime_docker_host,
                "compose", "--project-directory", project_directory,
                "-f", f"{project_directory}/compose.yaml", *arguments,
            ],
            cwd=PROJECT_ROOT, env=environment, check=True, capture_output=True,
            timeout=config.runtime_compose_timeout, creationflags=creationflags,
        )
    except (OSError, subprocess.SubprocessError):
        raise RuntimeError("전용 런타임의 DB 컨테이너 작업에 실패했습니다. 런타임과 접속 설정을 확인해 주세요.") from None
