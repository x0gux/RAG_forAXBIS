"""설정한 PostgreSQL에 Markdown 매뉴얼용 문서·청크 테이블을 준비한다."""

import psycopg

from app.core.config import PROJECT_ROOT, settings


def main() -> None:
    """SQL 마이그레이션을 순서대로 적용하고 기존 매뉴얼·대화·색인 상태를 보존하여 준비한다."""
    try:
        with psycopg.connect(
            settings.database_url.get_secret_value(),
            connect_timeout=settings.database_connect_timeout,
        ) as connection:
            for filename in (
                "001_manuals.sql", "002_file_only_manuals.sql", "003_conversations.sql", "004_index_state.sql",
                "005_document_imports.sql",
            ):
                migration = (PROJECT_ROOT / "migrations" / filename).read_text(encoding="utf-8")
                connection.execute(migration)
    except (OSError, psycopg.Error, ValueError):
        raise SystemExit(
            "매뉴얼 테이블 준비에 실패했습니다. 마이그레이션 파일과 PostgreSQL 접속 설정을 확인해 주세요."
        ) from None
    print("PostgreSQL: 매뉴얼·대화·검색 색인 상태 테이블 준비 완료")


if __name__ == "__main__":
    main()
