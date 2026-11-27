"""지정한 공식 모델 버전의 추론 파일을 프로젝트 models 폴더에 받는다."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from huggingface_hub import snapshot_download

from app.core.config import settings


def main() -> None:
    """JSON에 지정한 모델 버전을 설정한 저장 위치로 다운로드한다."""
    model_root = Path(settings.models_directory)
    with ThreadPoolExecutor(max_workers=2) as executor:
        downloads = {
            executor.submit(
                snapshot_download,
                repo_id=repo_id,
                revision=revision,
                local_dir=model_root / repo_id,
                allow_patterns=["*.json", "*.model", "*.pt", "*.bin", "*.safetensors", "README.md"],
                ignore_patterns=["onnx/*", "imgs/*", "assets/*"],
                max_workers=4,
            ): repo_id
            for repo_id, revision in settings.model_revisions.items()
        }
        for download in as_completed(downloads):
            print(f"{downloads[download]}: {download.result()}", flush=True)


if __name__ == "__main__":
    main()
