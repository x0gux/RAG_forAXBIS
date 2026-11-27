"""기존 Docker Desktop의 프로젝트 DB를 백업하고 전용 런타임으로 검증하여 이전한다."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from typing import Any

import httpx
import psycopg
from psycopg import sql

from app.core.config import Settings, settings
from app.core.runtime import running_runtime, run_compose

VOLUMES = {
    "postgres": ("/var/lib/postgresql", "postgres_data"),
    "qdrant": ("/qdrant/storage", "qdrant_storage"),
}
BACKUP_FILES = ("images.tar", "postgres-volume.tar", "qdrant-volume.tar")
NO_WINDOW = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def file_digest(path: Path) -> str:
    """대용량 백업 파일을 메모리에 올리지 않고 SHA256을 계산한다."""
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return digest


def database_fingerprint(*, config: Settings = settings) -> dict[str, Any]:
    """DB 원문을 출력하지 않고 SQL 행과 벡터·payload의 개수와 내용 해시를 수집한다."""
    tables = {}
    with psycopg.connect(
        config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
        options="-c default_transaction_read_only=on",
    ) as connection:
        connection.execute("SET TIME ZONE 'UTC'")
        names = connection.execute(
            "SELECT schemaname, tablename FROM pg_tables "
            "WHERE schemaname NOT IN ('pg_catalog', 'information_schema') ORDER BY 1, 2"
        ).fetchall()
        for schema, table in names:
            digest = hashlib.sha256()
            count = 0
            with connection.cursor(name=f"migration_rows_{len(tables)}") as cursor:
                cursor.execute(sql.SQL(
                    "SELECT to_jsonb(item)::text AS content FROM {}.{} AS item ORDER BY content"
                ).format(sql.Identifier(schema), sql.Identifier(table)))
                for row in cursor:
                    digest.update(row[0].encode("utf-8") + b"\n")
                    count += 1
            tables[f"{schema}.{table}"] = {"rows": count, "sha256": digest.hexdigest()}
    collections = {}
    headers = {"api-key": config.qdrant_api_key.get_secret_value()} if config.qdrant_api_key else {}
    with httpx.Client(base_url=str(config.qdrant_url), headers=headers, timeout=config.qdrant_timeout) as client:
        version = client.get("/")
        version.raise_for_status()
        listing = client.get("/collections")
        listing.raise_for_status()
        for item in sorted(listing.json()["result"]["collections"], key=lambda item: item["name"]):
            name = item["name"]
            information = client.get(f"/collections/{name}")
            information.raise_for_status()
            digest = hashlib.sha256()
            count = 0
            offset = None
            finished = False
            while not finished:
                body = {"limit": 128, "with_payload": True, "with_vector": True}
                if offset is not None:
                    body["offset"] = offset
                response = client.post(f"/collections/{name}/points/scroll", json=body)
                response.raise_for_status()
                result = response.json()["result"]
                for point in result["points"]:
                    content = json.dumps(point, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
                    digest.update(content.encode("utf-8") + b"\n")
                    count += 1
                offset = result["next_page_offset"]
                finished = offset is None
            collections[name] = {
                "points": count, "sha256": digest.hexdigest(),
                "config": information.json()["result"]["config"],
            }
        aliases = client.get("/aliases")
        aliases.raise_for_status()
        alias_list = sorted(aliases.json()["result"]["aliases"], key=lambda alias: alias["alias_name"])
    return {
        "postgres": tables,
        "qdrant": {"version": version.json()["version"], "collections": collections, "aliases": alias_list},
    }


def backup_source(*, restart_source: bool = True, config: Settings = settings) -> Path:
    """원본 두 DB만 정상 종료하여 이미지·볼륨을 백업하고 원문 없는 검증 목록을 기록한다."""
    source = [config.runtime_source_docker_executable, "--context", config.runtime_source_docker_context]
    containers = {
        "postgres": config.runtime_source_postgres_container,
        "qdrant": config.runtime_source_qdrant_container,
    }
    options = {
        "check": True, "capture_output": True, "encoding": "utf-8",
        "creationflags": NO_WINDOW, "timeout": config.runtime_compose_timeout,
    }
    manifest: dict[str, Any] = {
        "format": 1, "created_at": datetime.now(timezone.utc).isoformat(),
        "source_engine": subprocess.run([*source, "info", "--format", "{{.ID}}"], **options).stdout.strip(),
        "containers": {}, "images": {},
    }
    inspection = (
        '{"name":{{json .Name}},"image":{{json .Image}},"tag":{{json .Config.Image}},'
        '"mounts":{{json .Mounts}},"running":{{json .State.Running}}}'
    )
    for service, container in containers.items():
        metadata = json.loads(subprocess.run([*source, "inspect", "--format", inspection, container], **options).stdout)
        if not metadata["running"]:
            raise RuntimeError("백업할 원본 DB 컨테이너 두 개가 실행 중이어야 합니다.")
        mounts = [
            mount for mount in metadata["mounts"]
            if mount["Destination"] == VOLUMES[service][0] and mount["Type"] == "volume"
        ]
        if len(mounts) != 1:
            raise RuntimeError("원본 DB의 명명된 데이터 볼륨을 확인하지 못했습니다.")
        manifest["containers"][service] = {
            "name": container, "image": metadata["image"], "tag": metadata["tag"],
            "volume": mounts[0]["Name"], "destination": mounts[0]["Destination"],
        }
        image_tag = config.postgres_image if service == "postgres" else config.qdrant_image
        layers = json.loads(subprocess.run(
            [*source, "image", "inspect", "--format", "{{json .RootFS.Layers}}", metadata["image"]], **options,
        ).stdout)
        manifest["images"][service] = {"tag": image_tag, "layers": layers}
        subprocess.run([*source, "image", "tag", metadata["image"], image_tag], **options)
    manifest["data"] = database_fingerprint(config=config)
    directory = Path(config.runtime_backup_directory) / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory.mkdir(parents=True, mode=0o700)
    stopped = False
    completed = False
    try:
        # SQL과 벡터 저장소의 쓰기가 중단된 상태에서 두 볼륨을 함께 보존한다.
        stopped = True
        subprocess.run(
            [*source, "stop", "--time", str(int(config.runtime_shutdown_timeout)), *containers.values()], **options,
        )
        shutdown_inspection = (
            '{"exit_code":{{json .State.ExitCode}},"running":{{json .State.Running}},'
            '"oom_killed":{{json .State.OOMKilled}}}'
        )
        for service, container in containers.items():
            state = json.loads(subprocess.run(
                [*source, "inspect", "--format", shutdown_inspection, container], **options,
            ).stdout)
            # Qdrant의 entrypoint.sh는 SIGTERM을 자식에게 전달하고 wait 결과인 143을 반환한다.
            accepted_codes = (0, 143) if service == "qdrant" else (0,)
            if state["running"] or state["oom_killed"] or state["exit_code"] not in accepted_codes:
                raise RuntimeError("원본 DB가 정상 종료되지 않아 볼륨 백업을 중단했습니다.")
        subprocess.run([
            *source, "image", "save", "--output", str(directory / "images.tar"),
            config.postgres_image, config.qdrant_image,
        ], **options)
        for service, metadata in manifest["containers"].items():
            with (directory / f"{service}-volume.tar").open("wb") as archive:
                subprocess.run([
                    *source, "run", "--rm", "--network", "none", "--user", "0", "--entrypoint", "tar",
                    "--mount", f"type=volume,source={metadata['volume']},target=/source,readonly",
                    config.postgres_image, "--numeric-owner", "-C", "/source", "-cpf", "-", ".",
                ], check=True, stdout=archive, stderr=subprocess.PIPE,
                    timeout=config.runtime_compose_timeout, creationflags=NO_WINDOW)
        manifest["files"] = {name: file_digest(directory / name) for name in BACKUP_FILES}
        (directory / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        completed = True
    finally:
        if stopped and (restart_source or not completed):
            subprocess.run([*source, "start", *containers.values()], **options)
    print(f"원본 DB 백업 완료: {directory}", flush=True)
    return directory


def restore_backup(
    directory: Path, *, source_already_stopped: bool = False, config: Settings = settings,
) -> None:
    """검증된 백업을 빈 런타임 볼륨에 복원하고 내용 일치 실패 시 원본 DB를 다시 시작한다."""
    source = [config.runtime_source_docker_executable, "--context", config.runtime_source_docker_context]
    source_names = [config.runtime_source_postgres_container, config.runtime_source_qdrant_container]
    target = [*config.runtime_command, "docker", "--host", config.runtime_docker_host]
    options = {
        "check": True, "capture_output": True, "encoding": "utf-8",
        "creationflags": NO_WINDOW, "timeout": config.runtime_compose_timeout,
    }
    directory = directory.resolve(strict=True)
    stopped = source_already_stopped
    verified = False
    try:
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        if manifest["format"] != 1:
            raise RuntimeError("지원하지 않는 런타임 백업 형식입니다.")
        expected_images = {"postgres": config.postgres_image, "qdrant": config.qdrant_image}
        if any(manifest["images"][service]["tag"] != tag for service, tag in expected_images.items()):
            raise RuntimeError("백업의 DB 이미지와 현재 설정이 다릅니다. 동일한 이미지로 복원해 주세요.")
        for name in BACKUP_FILES:
            if file_digest(directory / name) != manifest["files"][name]:
                raise RuntimeError("백업 파일의 SHA256이 일치하지 않아 복원을 중단했습니다.")
        source_engine = subprocess.run([*source, "info", "--format", "{{.ID}}"], **options).stdout.strip()
        if source_engine != manifest["source_engine"]:
            raise RuntimeError("백업한 원본 Docker Engine과 현재 원본이 다릅니다.")
        if not source_already_stopped:
            if database_fingerprint(config=config) != manifest["data"]:
                raise RuntimeError("백업 이후 원본 DB 내용이 변경되었습니다. 새 백업을 만들어 주세요.")
            stopped = True
            subprocess.run([*source, "stop", "--time", str(int(config.runtime_shutdown_timeout)), *source_names], **options)
        with running_runtime(config=config):
            target_started = False
            try:
                target_engine = subprocess.run([*target, "info", "--format", "{{.ID}}"], **options).stdout.strip()
                if target_engine == source_engine:
                    raise RuntimeError("원본과 대상 Docker Engine이 같아 이전을 중단했습니다.")
                location = subprocess.run(
                    [*config.runtime_command, "wslpath", "-a", str(directory)], **options,
                ).stdout.strip()
                subprocess.run([*target, "image", "load", "--input", f"{location}/images.tar"], **options)
                for metadata in manifest["images"].values():
                    layers = json.loads(subprocess.run(
                        [*target, "image", "inspect", "--format", "{{json .RootFS.Layers}}", metadata["tag"]], **options,
                    ).stdout)
                    if layers != metadata["layers"]:
                        raise RuntimeError("원본과 대상의 Linux 이미지 레이어가 일치하지 않습니다.")
                for service, (_, logical_name) in VOLUMES.items():
                    volume = f"llmrag_{logical_name}"
                    subprocess.run([
                        *target, "volume", "create", "--label", "com.docker.compose.project=llmrag",
                        "--label", f"com.docker.compose.volume={logical_name}", volume,
                    ], **options)
                    result = subprocess.run([
                        *target, "run", "--rm", "--network", "none", "--user", "0", "--entrypoint", "sh",
                        "--mount", f"type=volume,source={volume},target=/target,readonly", config.postgres_image,
                        "-c", 'entry=$(find /target -mindepth 1 -maxdepth 1 -print -quit) || exit 2; test -z "$entry"',
                    ], **{**options, "check": False})
                    if result.returncode == 1:
                        raise RuntimeError(f"대상 볼륨 {volume}이 비어 있지 않아 덮어쓰지 않았습니다.")
                    if result.returncode != 0:
                        raise RuntimeError("대상 볼륨의 내용을 확인하지 못해 복원을 중단했습니다.")
                for service, (_, logical_name) in VOLUMES.items():
                    subprocess.run([
                        *target, "run", "--rm", "--network", "none", "--user", "0", "--entrypoint", "tar",
                        "--mount", f"type=volume,source=llmrag_{logical_name},target=/target",
                        "--mount", f"type=bind,source={location}/{service}-volume.tar,target=/archive,readonly",
                        config.postgres_image, "--numeric-owner", "--same-owner", "-C", "/target", "-xpf", "/archive",
                    ], **options)
                target_started = True
                run_compose([
                    "up", "-d", "--wait", "--wait-timeout", str(int(config.runtime_compose_timeout)), "postgres", "qdrant",
                ], config=config)
                deadline = time.monotonic() + config.runtime_start_timeout
                state = None
                while state is None and time.monotonic() < deadline:
                    try:
                        state = database_fingerprint(config=config)
                    except (psycopg.OperationalError, httpx.ConnectError):
                        # WSL의 localhost 전달은 컨테이너 기동 직후 잠시 늦게 준비될 수 있다.
                        time.sleep(1)
                if state != manifest["data"]:
                    raise RuntimeError("복원한 DB의 행·벡터·설정 검증이 원본과 일치하지 않습니다.")
                (directory / "migration-result.json").write_text(json.dumps({
                    "verified_at": datetime.now(timezone.utc).isoformat(), "target_engine": target_engine,
                    "data": state, "verified": True,
                }, ensure_ascii=False, indent=2), encoding="utf-8")
                verified = True
            finally:
                if target_started and not verified:
                    run_compose(["stop", "--timeout", str(int(config.runtime_shutdown_timeout)), "postgres", "qdrant"], config=config)
    finally:
        if stopped and not verified:
            subprocess.run([*source, "start", *source_names], **options)
    print("전용 런타임 이전 완료: SQL 행·검색 벡터·payload·컬렉션 설정 일치 확인", flush=True)


def main() -> None:
    """백업 전용·기존 백업 복원·전체 이전 모드를 선택하고 실패 원문에서 비밀값 노출을 막는다."""
    parser = argparse.ArgumentParser(description="Docker Desktop DB를 전용 런타임으로 이전")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--backup-only", action="store_true", help="원본 백업 후 원본 DB 다시 시작")
    modes.add_argument("--restore", type=Path, metavar="BACKUP_DIRECTORY", help="기존 백업을 빈 런타임으로 복원")
    arguments = parser.parse_args()
    try:
        if arguments.restore is not None:
            restore_backup(arguments.restore)
        elif arguments.backup_only:
            backup_source()
        else:
            directory = backup_source(restart_source=False)
            restore_backup(directory, source_already_stopped=True)
    except RuntimeError as error:
        raise SystemExit(str(error)) from None
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, psycopg.Error, httpx.HTTPError):
        raise SystemExit("런타임 이전에 실패했습니다. 백업 파일과 원본 DB 실행 상태를 확인해 주세요.") from None


if __name__ == "__main__":
    main()
