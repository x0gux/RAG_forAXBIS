"""공식 Ubuntu 이미지와 Docker Engine으로 프로젝트 전용 WSL 런타임을 설치한다."""

import hashlib
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

import httpx

from app.core.config import Settings, settings


DOCKER_INSTALL_SCRIPT = r"""set -eu
export DEBIAN_FRONTEND=noninteractive
. /etc/os-release
if [ "$ID" != ubuntu ]; then
    printf '%s\n' 'This runtime requires Ubuntu.' >&2
    exit 1
fi
if ! dpkg-query -W -f='${Status}' docker-ce 2>/dev/null | grep -qx 'install ok installed'; then
    apt-get update
    apt-get install -y ca-certificates curl python3
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL "$1/gpg" -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
    cat > /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: $1
Suites: $VERSION_CODENAME
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
    apt-get update
    apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
elif ! docker compose version >/dev/null 2>&1; then
    apt-get update
    apt-get install -y docker-compose-plugin
fi
if ! command -v python3 >/dev/null 2>&1; then
    apt-get update
    apt-get install -y python3
fi
python3 - <<'PY'
import configparser
from pathlib import Path

path = Path('/etc/wsl.conf')
configuration = configparser.ConfigParser()
configuration.read(path)
if not configuration.has_section('boot'):
    configuration.add_section('boot')
if configuration.get('boot', 'systemd', fallback=None) != 'true':
    configuration.set('boot', 'systemd', 'true')
    with path.open('w', encoding='utf-8') as stream:
        configuration.write(stream)
PY
"""


def download_runtime_image(*, config: Settings = settings) -> Path:
    """공식 체크섬을 대조하여 검증된 WSL 이미지 파일을 내려받는다."""
    directory = Path(config.runtime_download_directory)
    directory.mkdir(parents=True, exist_ok=True)
    filename = Path(urlsplit(str(config.runtime_rootfs_url)).path).name
    destination = directory / filename
    timeout = httpx.Timeout(config.runtime_install_timeout, connect=config.http_connect_timeout)
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        response = client.get(str(config.runtime_rootfs_checksum_url))
        response.raise_for_status()
        checksums = {}
        for line in response.text.splitlines():
            digest, separator, candidate = line.partition(" ")
            if separator:
                checksums[candidate.strip().lstrip("*")] = digest.lower()
        expected = checksums.get(filename)
        if expected is None or len(expected) != 64 or any(character not in "0123456789abcdef" for character in expected):
            raise ValueError("공식 체크섬 목록에서 설정한 WSL 이미지의 SHA256을 확인하지 못했습니다.")
        if destination.is_file():
            with destination.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if digest != expected:
                raise ValueError("보관된 WSL 이미지의 SHA256이 공식 체크섬과 다릅니다.")
        else:
            partial = destination.with_name(destination.name + ".part")
            digest = hashlib.sha256()
            downloaded = 0
            next_progress = 32 * 1024 * 1024
            with client.stream("GET", str(config.runtime_rootfs_url)) as download:
                download.raise_for_status()
                with partial.open("wb") as stream:
                    for chunk in download.iter_bytes():
                        digest.update(chunk)
                        stream.write(chunk)
                        downloaded += len(chunk)
                        if downloaded >= next_progress:
                            print(f"Ubuntu 이미지 다운로드: {downloaded // (1024 * 1024)} MiB", flush=True)
                            next_progress = downloaded + 32 * 1024 * 1024
            if digest.hexdigest() != expected:
                raise ValueError("내려받은 WSL 이미지의 SHA256이 공식 체크섬과 다릅니다.")
            partial.replace(destination)
    return destination


def install_runtime(*, config: Settings = settings) -> None:
    """기존 배포판과 데이터를 보존하며 전용 Ubuntu와 Docker Engine을 준비한다."""
    process_options = {
        "capture_output": True,
        "check": True,
        "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0),
    }
    result = subprocess.run(
        [config.runtime_wsl_executable, "--list", "--quiet"],
        timeout=config.runtime_start_timeout,
        **process_options,
    )
    distributions = [name.strip().lstrip("\ufeff") for name in result.stdout.decode("utf-16-le").splitlines()]
    if config.runtime_distribution not in distributions:
        directory = Path(config.runtime_install_directory)
        if directory.exists() and any(directory.iterdir()):
            raise ValueError("런타임 설치 폴더가 비어 있지 않아 새 WSL 배포판을 가져올 수 없습니다.")
        image = download_runtime_image(config=config)
        directory.mkdir(parents=True, exist_ok=True)
        print("체크섬을 확인한 Ubuntu 이미지를 전용 WSL 배포판으로 설치합니다.", flush=True)
        subprocess.run(
            [config.runtime_wsl_executable, "--import", config.runtime_distribution, str(directory), str(image), "--version", "2"],
            timeout=config.runtime_install_timeout,
            **process_options,
        )
    else:
        print("설치된 전용 WSL 배포판을 사용합니다.", flush=True)

    print("전용 WSL의 Docker Engine과 Compose 플러그인을 준비합니다.", flush=True)
    subprocess.run(
        [*config.runtime_command, "sh", "-s", "--", str(config.runtime_docker_repository_url).rstrip("/")],
        input=DOCKER_INSTALL_SCRIPT.encode("utf-8"),
        timeout=config.runtime_install_timeout,
        **process_options,
    )
    init = subprocess.run(
        [*config.runtime_command, "ps", "-p", "1", "-o", "comm="],
        timeout=config.runtime_start_timeout,
        **process_options,
    )
    if init.stdout.decode("utf-8").strip() != "systemd":
        # systemd 전환이 필요한 경우에도 해당 프로젝트 배포판만 다시 시작한다.
        subprocess.run(
            [*config.runtime_command, "service", "docker", "stop"],
            timeout=config.runtime_shutdown_timeout,
            **process_options,
        )
        subprocess.run(
            [config.runtime_wsl_executable, "--terminate", config.runtime_distribution],
            timeout=config.runtime_shutdown_timeout,
            **process_options,
        )
    subprocess.run(
        [*config.runtime_command, "systemctl", "enable", "--now", "docker"],
        timeout=config.runtime_start_timeout,
        **process_options,
    )
    subprocess.run(
        [*config.runtime_command, "docker", "--host", config.runtime_docker_host, "info", "--format", "{{.ServerVersion}}"],
        timeout=config.runtime_start_timeout,
        **process_options,
    )
    print(f"전용 Docker 런타임 준비 완료: {config.runtime_distribution}", flush=True)


def main() -> None:
    """설정에 지정한 전용 런타임을 설치하고 실패는 비밀값 없이 명시한다."""
    try:
        install_runtime()
    except (OSError, subprocess.SubprocessError, httpx.HTTPError, ValueError) as error:
        raise SystemExit(
            f"전용 런타임 설치에 실패했습니다. WSL·네트워크·설치 경로를 확인해 주세요. ({type(error).__name__})"
        ) from None


if __name__ == "__main__":
    main()
