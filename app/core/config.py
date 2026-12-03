"""JSON의 실행 설정과 환경변수·.env의 비밀값을 분리해 읽는다."""

from pathlib import Path
from typing import Literal
from urllib.parse import quote, urlunsplit

from pydantic import Field, HttpUrl, SecretStr, ValidationInfo, field_validator, model_validator
from pydantic_settings import (
    BaseSettings,
    InitSettingsSource,
    JsonConfigSettingsSource,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SECRET_FIELDS = frozenset({
    "database_password", "postgres_admin_password", "qdrant_api_key", "llm_api_key",
    "openai_api_key", "anthropic_api_key", "gemini_api_key", "nvidia_api_key",
})


class Settings(BaseSettings):
    """필수 실행 설정은 JSON에서 검증하고 인증 정보는 비밀 소스에서만 읽는다."""

    model_config = SettingsConfigDict(
        json_file=PROJECT_ROOT / "config/settings.json",
        json_file_encoding="utf-8",
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="forbid",
        hide_input_in_errors=True,
    )

    app_name: str = Field(min_length=1)
    app_env: Literal["development", "test", "production"]
    server_url: HttpUrl
    server_reload: bool
    python_executable: str = Field(min_length=1)
    main_path: str
    api_prefix: str
    docs_path: str
    health_path: str
    ui_export_directory: str = Field(min_length=1)

    runtime_distribution: str = Field(min_length=1)
    runtime_install_directory: str = Field(min_length=1)
    runtime_download_directory: str = Field(min_length=1)
    runtime_backup_directory: str = Field(min_length=1)
    runtime_rootfs_url: HttpUrl
    runtime_rootfs_checksum_url: HttpUrl
    runtime_docker_repository_url: HttpUrl
    runtime_wsl_executable: str = Field(min_length=1)
    runtime_docker_host: str = Field(min_length=1)
    runtime_source_docker_context: str = Field(min_length=1)
    runtime_source_docker_executable: str = Field(min_length=1)
    runtime_source_postgres_container: str = Field(min_length=1)
    runtime_source_qdrant_container: str = Field(min_length=1)
    runtime_start_timeout: float = Field(gt=0)
    runtime_install_timeout: float = Field(gt=0)
    runtime_compose_timeout: float = Field(gt=0)
    runtime_shutdown_timeout: float = Field(gt=0)

    postgres_host: str = Field(min_length=1)
    postgres_port: int = Field(ge=1, le=65535)
    postgres_database: str = Field(min_length=1)
    postgres_user: str = Field(min_length=1)
    postgres_admin_user: str = Field(min_length=1)
    postgres_container_port: int = Field(ge=1, le=65535)
    postgres_image: str = Field(min_length=1)

    qdrant_url: HttpUrl
    qdrant_image: str = Field(min_length=1)
    qdrant_container_port: int = Field(ge=1, le=65535)
    qdrant_grpc_port: int = Field(ge=1, le=65535)
    qdrant_grpc_container_port: int = Field(ge=1, le=65535)
    qdrant_collection: str = Field(min_length=1)
    qdrant_vector_size: int = Field(ge=1)
    qdrant_distance: Literal["Cosine", "Euclid", "Dot", "Manhattan"]
    embedding_model: str = Field(min_length=1)
    reranker_model: str = Field(min_length=1)
    models_directory: str = Field(min_length=1)
    model_revisions: dict[str, str] = Field(min_length=1)
    embedding_max_length: int = Field(ge=1)
    reranker_max_length: int = Field(ge=1)
    reranker_batch_size: int = Field(ge=1)
    model_device: str = Field(min_length=1)
    model_warmup_on_start: bool = False

    manuals_directory: str = Field(min_length=1)
    document_source_directory: str = Field(min_length=1)
    document_markdown_directory: str = Field(min_length=1)
    document_jsonl_directory: str = Field(min_length=1)
    document_exports_manifest: str = Field(min_length=1)
    query_terms_path: str = Field(default="config/query_terms.json")
    document_excluded_directories: list[str]
    document_excluded_files: list[str] = Field(default_factory=list)
    office_powershell_executable: str = Field(min_length=1)
    document_export_timeout_seconds: int = Field(ge=1)
    document_ocr_detection_model: str = Field(min_length=1)
    document_ocr_classification_model: str = Field(min_length=1)
    document_ocr_recognition_model: str = Field(min_length=1)
    document_ocr_min_confidence: float = Field(ge=0, le=1)
    document_ocr_threads: int = Field(ge=1)
    manual_max_upload_bytes: int = Field(ge=1)
    manual_chunk_max_characters: int = Field(ge=1)
    manual_table_max_characters: int = Field(ge=1)
    manual_index_batch_size: int = Field(ge=1)

    rag_candidate_limit: int = Field(ge=1)
    rag_catalog_batch_size: int = Field(ge=1)
    rag_neighbor_window: int = Field(ge=0)
    rag_neighbor_limit: int = Field(ge=0)
    index_check_interval_seconds: int = Field(ge=0)
    index_lock_timeout_ms: int = Field(ge=1)
    rag_max_candidates: int = Field(ge=1)
    rag_max_input_tokens: int = Field(ge=1)
    rag_max_output_tokens: int = Field(ge=1)
    rag_max_additional_searches: int = Field(ge=0)
    rag_min_relevance_score: float = Field(ge=0, le=1, allow_nan_inf=False)

    conversation_max_turns: int = Field(ge=1)
    conversation_ttl_seconds: int = Field(ge=1)
    conversation_rewrite_max_tokens: int = Field(ge=1)

    openai_api_base_url: HttpUrl
    anthropic_api_base_url: HttpUrl
    gemini_api_base_url: HttpUrl
    nvidia_api_base_url: HttpUrl
    llm_timeout: float = Field(gt=0)

    http_timeout: float = Field(gt=0)
    http_connect_timeout: float = Field(gt=0)
    database_connect_timeout: int = Field(ge=1)
    qdrant_timeout: int = Field(ge=1)

    database_password: SecretStr | None = None
    postgres_admin_password: SecretStr | None = None
    qdrant_api_key: SecretStr | None = None
    llm_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    gemini_api_key: SecretStr | None = None
    nvidia_api_key: SecretStr | None = None

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """공개 설정은 JSON에서, 비밀값은 환경변수·.env에서만 공급한다."""
        json_source = JsonConfigSettingsSource(settings_cls)
        if SECRET_FIELDS.intersection(key.lower() for key in json_source()):
            raise ValueError("비밀값은 JSON이 아닌 환경변수나 .env에 설정해 주세요.")

        secret_sources = []
        for source in (env_settings, dotenv_settings):
            values = {key: value for key, value in source().items() if key in SECRET_FIELDS}
            secret_sources.append(InitSettingsSource(settings_cls, init_kwargs=values))
        return (init_settings, json_source, *secret_sources)

    @field_validator(
        "server_url", "qdrant_url", "openai_api_base_url", "anthropic_api_base_url",
        "gemini_api_base_url", "nvidia_api_base_url",
        "runtime_rootfs_url", "runtime_rootfs_checksum_url", "runtime_docker_repository_url",
    )
    @classmethod
    def validate_service_url(cls, value: HttpUrl, info: ValidationInfo) -> HttpUrl:
        """서비스 주소의 인증 정보 노출과 실행 주소의 잘못된 경로를 방지한다."""
        if value.username or value.password or value.query or value.fragment:
            raise ValueError("서비스 URL에는 인증 정보·쿼리·프래그먼트를 넣지 마세요.")
        if info.field_name == "server_url" and (
            value.scheme != "http" or value.path not in (None, "/")
        ):
            raise ValueError("server_url에는 경로와 인증 정보가 없는 HTTP 주소를 지정해 주세요.")
        return value

    @field_validator("runtime_docker_host")
    @classmethod
    def validate_runtime_docker_host(cls, value: str) -> str:
        """전용 WSL 안의 Unix 소켓만 허용해 다른 엔진이나 인증 URL로 연결하지 않는다."""
        if not value.startswith("unix:///") or any(character in value for character in ("@", "?", "#")):
            raise ValueError("runtime_docker_host에는 전용 WSL의 unix:/// 소켓 주소를 지정해 주세요.")
        return value

    @model_validator(mode="after")
    def validate_search_limits(self) -> "Settings":
        """한 번에 검색할 후보 수가 전체 검색 한도를 넘지 않도록 검증한다."""
        if self.rag_candidate_limit > self.rag_max_candidates:
            raise ValueError("rag_candidate_limit는 rag_max_candidates 이하로 지정해 주세요.")
        return self

    @field_validator("main_path", "api_prefix", "docs_path", "health_path")
    @classmethod
    def validate_route_path(cls, value: str, info: ValidationInfo) -> str:
        """메인 화면에만 루트 경로를 허용하고 끝 슬래시·쿼리·프래그먼트를 검증한다."""
        if (
            not value.startswith("/")
            or (value.endswith("/") and (value != "/" or info.field_name != "main_path"))
            or "?" in value
            or "#" in value
        ):
            raise ValueError("경로는 /로 시작하고 끝 슬래시·쿼리·프래그먼트 없이 지정해 주세요. main_path에는 /를 사용할 수 있습니다.")
        return value

    @field_validator(
        "python_executable", "embedding_model", "reranker_model", "models_directory",
        "manuals_directory", "ui_export_directory",
        "document_source_directory", "document_markdown_directory", "document_jsonl_directory",
        "document_exports_manifest", "office_powershell_executable", "query_terms_path",
        "document_ocr_detection_model", "document_ocr_classification_model", "document_ocr_recognition_model",
        "runtime_install_directory", "runtime_download_directory", "runtime_backup_directory",
    )
    @classmethod
    def resolve_project_path(cls, value: str) -> str:
        """상대 파일 경로를 실행 위치와 무관한 프로젝트 기준 절대 경로로 바꾼다."""
        path = Path(value)
        return str(path if path.is_absolute() else PROJECT_ROOT / path)

    @property
    def runtime_command(self) -> list[str]:
        """전용 WSL 배포판의 root 사용자로 Linux 명령을 실행하는 인자를 구성한다."""
        return [
            self.runtime_wsl_executable, "--distribution", self.runtime_distribution,
            "--user", "root", "--exec",
        ]

    @property
    def llm_api_keys(self) -> dict[str, SecretStr]:
        """전용 키를 우선하고 기존 공통 키의 접두어로 OpenAI·Claude를 판별한다."""
        keys = {}
        for provider, key in (
            ("openai", self.openai_api_key), ("anthropic", self.anthropic_api_key),
            ("gemini", self.gemini_api_key), ("nvidia", self.nvidia_api_key),
        ):
            if key is not None and key.get_secret_value().strip():
                keys[provider] = key
        if self.llm_api_key is not None and self.llm_api_key.get_secret_value().strip():
            legacy_key = self.llm_api_key.get_secret_value()
            if legacy_key.startswith("sk-ant-"):
                keys.setdefault("anthropic", self.llm_api_key)
            elif legacy_key.startswith("sk-"):
                keys.setdefault("openai", self.llm_api_key)
            elif not keys:
                raise ValueError("LLM_API_KEY의 제공자를 판별할 수 없습니다. 제공자별 API 키를 설정해 주세요.")
        return keys

    @property
    def database_url(self) -> SecretStr:
        """JSON 접속 설정과 별도로 보관한 비밀번호로 보호된 DB 주소를 구성한다."""
        if self.database_password is None:
            raise ValueError(".env에 DATABASE_PASSWORD를 설정해 주세요.")
        host = f"[{self.postgres_host}]" if ":" in self.postgres_host else self.postgres_host
        credentials = (
            f"{quote(self.postgres_user, safe='')}:"
            f"{quote(self.database_password.get_secret_value(), safe='')}"
        )
        address = urlunsplit((
            "postgresql", f"{credentials}@{host}:{self.postgres_port}",
            f"/{quote(self.postgres_database, safe='')}", "", "",
        ))
        return SecretStr(address)


settings = Settings()
