"""전용 런타임의 PostgreSQL 컨테이너와 애플리케이션 계정을 초기화한다."""

import argparse
import secrets

import psycopg
from dotenv import set_key
from pydantic import SecretStr
from psycopg import sql

from app.core.config import PROJECT_ROOT, Settings, settings
from app.core.runtime import running_runtime, run_compose


def initialize_database(*, config: Settings = settings) -> Settings:
    """기존 비밀값·데이터를 유지하며 DB와 앱 계정을 준비하고 사용할 설정을 반환한다."""
    env_path = PROJECT_ROOT / ".env"
    app_password = config.database_password
    admin_password = config.postgres_admin_password
    if app_password is None:
        app_password = SecretStr(secrets.token_urlsafe(32))
        set_key(str(env_path), "DATABASE_PASSWORD", app_password.get_secret_value())
    if admin_password is None:
        admin_password = SecretStr(secrets.token_urlsafe(32))
        set_key(str(env_path), "POSTGRES_ADMIN_PASSWORD", admin_password.get_secret_value())
    # 같은 프로세스에서 이어서 시작하는 API도 새로 만든 인증값을 사용한다.
    config.database_password = app_password
    config.postgres_admin_password = admin_password

    print("전용 런타임의 PostgreSQL 컨테이너를 준비합니다.", flush=True)
    run_compose([
        "up", "-d", "--wait", "--wait-timeout", str(int(config.runtime_compose_timeout)), "postgres",
    ], config=config)
    try:
        with psycopg.connect(
            host=config.postgres_host, port=config.postgres_port, dbname=config.postgres_database,
            user=config.postgres_admin_user, password=admin_password.get_secret_value(),
            connect_timeout=config.database_connect_timeout, autocommit=True,
        ) as connection:
            role_exists = connection.execute(
                "SELECT 1 FROM pg_roles WHERE rolname = %s", (config.postgres_user,),
            ).fetchone()
            if role_exists is None:
                connection.execute(
                    sql.SQL(
                        "CREATE ROLE {} LOGIN PASSWORD {} "
                        "NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION"
                    ).format(sql.Identifier(config.postgres_user), sql.Literal(app_password.get_secret_value()))
                )
            owner = connection.execute(
                "SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = %s",
                (config.postgres_database,),
            ).fetchone()[0]
            if owner != config.postgres_user:
                connection.execute(
                    sql.SQL("ALTER DATABASE {} OWNER TO {}").format(
                        sql.Identifier(config.postgres_database), sql.Identifier(config.postgres_user),
                    )
                )
        with psycopg.connect(
            config.database_url.get_secret_value(), connect_timeout=config.database_connect_timeout,
        ) as connection:
            connection.execute("SELECT 1")
            role = connection.execute(
                "SELECT current_database(), current_user, rolsuper, rolcreatedb, "
                "rolcreaterole, rolreplication FROM pg_roles WHERE rolname = current_user"
            ).fetchone()
            expected = (
                config.postgres_database, config.postgres_user, False, False, False, False,
            )
            if role != expected:
                raise SystemExit("프로젝트 DB 계정 또는 권한이 예상한 설정과 다릅니다.")
    except psycopg.Error:
        raise SystemExit(
            "PostgreSQL 초기화 또는 접속에 실패했습니다. 런타임과 기존 인증 설정을 확인해 주세요."
        ) from None
    print(
        f"PostgreSQL 연결 완료: host={config.postgres_host} port={config.postgres_port} "
        f"database={config.postgres_database} user={config.postgres_user}", flush=True,
    )
    return config


def main() -> None:
    """전용 런타임을 시작해 PostgreSQL을 초기화하거나 데이터를 유지한 채 중지한다."""
    parser = argparse.ArgumentParser(description="프로젝트 PostgreSQL 초기화·중지")
    parser.add_argument("--stop", action="store_true", help="DB 변경 없이 컨테이너만 중지")
    args = parser.parse_args()
    try:
        with running_runtime():
            if args.stop:
                run_compose(["stop", "-t", str(int(settings.runtime_shutdown_timeout)), "postgres"])
                print("PostgreSQL 컨테이너를 중지했습니다.")
            else:
                initialize_database()
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
