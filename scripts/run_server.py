"""전용 런타임과 DB를 먼저 준비하고 설정한 주소에서 통합 서버를 실행한다."""

import subprocess

from contextlib import closing
from pathlib import Path

import httpx
from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse
import uvicorn

from app.core.config import PROJECT_ROOT, settings
from app.core.runtime import running_runtime, run_compose
from scripts.initialize_postgres import initialize_database


def main() -> None:
    """런타임·DB·대화 테이블과 검색 연결이 준비된 뒤 API와 UI를 실행한다."""
    try:
        with running_runtime(config=settings):
            config = initialize_database(config=settings)
            run_compose([
                "up", "-d", "--wait", "--wait-timeout", str(int(config.runtime_compose_timeout)), "qdrant",
            ], config=config)
            subprocess.run(
                [config.python_executable, "-m", "scripts.initialize_manuals"],
                cwd=PROJECT_ROOT, check=True,
            )
            with closing(QdrantClient(
                url=str(config.qdrant_url),
                api_key=config.qdrant_api_key.get_secret_value() if config.qdrant_api_key else None,
                timeout=config.qdrant_timeout,
            )) as client:
                client.get_collections()
            if not Path(config.ui_export_directory).is_dir():
                raise RuntimeError(
                    "React UI 빌드 결과가 없습니다. ui-next에서 npm install과 npm run build를 실행해 주세요."
                )
            server_url = str(config.server_url).rstrip("/")
            print(f"Main: {server_url}{config.main_path.rstrip('/')}/", flush=True)
            print(f"API docs: {server_url}{config.docs_path}", flush=True)
            uvicorn.run(
                "app.main:app", host=config.server_url.host.strip("[]"),
                port=config.server_url.port, reload=config.server_reload,
            )
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from None
    except subprocess.CalledProcessError:
        raise SystemExit("DB 테이블 준비에 실패해 서버를 시작하지 않았습니다.") from None
    except (httpx.HTTPError, ResponseHandlingException, UnexpectedResponse):
        raise SystemExit("Qdrant 연결 또는 인증을 확인하지 못해 서버를 시작하지 않았습니다.") from None


if __name__ == "__main__":
    main()
