# 매뉴얼 RAG 서버

장비 매뉴얼 검색·답변 시스템을 위한 FastAPI 서버와 React(Next.js) UI입니다. FastAPI가 API와 UI 빌드 결과를 함께 서빙하므로 한 번 실행하면 설정된 서버 주소에서 화면도 함께 사용할 수 있습니다. Windows의 프로젝트 전용 WSL 2 배포판에서 Docker Engine과 PostgreSQL·Qdrant를 실행하고, API와 모델 추론은 JSON에 지정한 Windows Python 가상환경을 사용합니다. URL·포트·경로 등 공개 설정은 [config/settings.json](config/settings.json) 한곳에서 관리합니다.

[ui-next/](ui-next/)는 서빙되는 React UI 소스입니다. 배포에는 `ui-next` 안에서 `npm install && npm run build`로 만든 `out/` 빌드 결과가 필요하고, 화면을 고치는 동안에는 `npm run dev`로 개발 서버에서 바로 검증할 수 있습니다. 자세한 연결 방식은 [ui-next/README.md](ui-next/README.md)에 정리되어 있습니다.

질문 API는 Qdrant의 식별자 정확 검색·벡터 검색, 로컬 임베딩·재정렬, 입력 토큰 제한과 OpenAI·Claude 답변 생성을 연결합니다. 질문에서 등록된 제조사·로봇 모델을 확인하면 해당 메타데이터로 검색 범위를 좁힙니다. 검색량은 서버가 자동으로 조절하며, 근거가 부족하면 설정된 횟수 안에서 추가 검색합니다. PostgreSQL에 등록 문서가 없으면 매뉴얼을 참조하지 않은 일반 AI 답변을 생성합니다. 등록 문서가 있는데 색인이 없거나 손상되었으면 복구를 시도하고, 실패하면 서비스 오류로 알립니다.

원본 문서는 Markdown(`.md`)으로 관리합니다. 매뉴얼 등록 화면이나 API에 파일 하나를 올리면 파일명에서 문서명을 만들고, 문서에 명시된 제조사·로봇 모델·매뉴얼 버전을 추출합니다. 이 정보를 각 청크에 붙여 JSONL 변환, PostgreSQL 저장과 Qdrant 색인을 처리합니다. 화면 한 곳에서 채팅과 매뉴얼 등록을 모두 제공합니다. 등록에는 AI API 키가 필요하지 않습니다. 채팅에서는 제공자를 선택하고 API 키를 연결한 뒤 모델과 해당 모델이 지원하는 추론 수준을 선택합니다. 환경변수나 `.env`에 등록한 키도 사용할 수 있습니다. 최근 대화는 PostgreSQL에 세션별로 보관하고 후속 질문의 맥락을 해석하는 데 사용합니다.

코드 작성·수정 시 [AGENTS.md](AGENTS.md)의 공통 규칙을 따릅니다. 헬퍼·래퍼 함수와 방어용 조기 반환을 최소화하고, 추가하거나 수정하는 클래스와 함수에는 역할을 설명하는 한국어 docstring을 작성합니다.

## 실행

처음 사용하는 PC에는 [WSL 2](https://learn.microsoft.com/en-us/windows/wsl/install)가 준비되어 있어야 합니다. 아래의 `python` 명령은 JSON의 `python_executable`에 지정한 가상환경이 활성화된 프로젝트 루트 CMD에서 실행합니다.

```cmd
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m scripts.install_runtime
```

[scripts/install_runtime.py](scripts/install_runtime.py)는 JSON의 공식 Ubuntu 이미지와 SHA256 목록을 읽어 검증한 뒤 전용 배포판을 등록하고 Docker Engine·Compose 플러그인을 설치합니다. 이미 등록된 배포판은 다시 가져오지 않으며, 기존 설치 폴더가 비어 있지 않은데 배포판 등록이 없으면 덮어쓰지 않고 실패합니다. systemd 전환이 필요할 때도 해당 프로젝트 배포판만 다시 시작합니다. 첫 설치에는 인터넷 연결이 필요합니다.

설치 후 [scripts/start_api.bat](scripts/start_api.bat)을 더블클릭하면 전용 WSL과 Docker Engine을 시작하고, PostgreSQL·Qdrant와 테이블을 준비한 뒤 API와 UI를 실행합니다. 배치 파일은 JSON의 `python_executable`로 지정한 가상환경을 사용하고 프로젝트 루트에서 실행하므로, 어느 폴더에서 실행해도 됩니다. Docker Desktop 앱 실행은 필요하지 않습니다.

프로젝트 루트의 CMD에서는 다음 명령을 사용합니다.

```cmd
scripts\start_api.bat
```

시작 시 저장소 준비에 실패하면 서버를 실행하지 않고 오류를 알립니다. 준비가 끝나면 실제 UI와 API 문서 주소가 콘솔에 출력됩니다.

- 메인 화면: `server_url` + `main_path` (현재 `/`)
- API 문서: `server_url` + `docs_path`
- 서버 확인: `server_url` + `health_path`
- 종료: 실행한 CMD 창에서 `Ctrl+C`

서버를 직접 실행할 때도 주소와 포트를 명령에 쓰지 않습니다.

```cmd
python -m scripts.run_server
```

`requirements.txt`는 API·UI 서빙, 로컬 모델 추론과 OpenAI·Anthropic SDK 의존성을 포함합니다. 런타임 설치는 최초 준비용이며, 일반 서버 실행 때 이미 설치한 이미지를 다시 내려받거나 배포판을 다시 등록하지 않습니다.

## 설정 관리

`app/core/config.py`가 JSON을 Pydantic으로 검증합니다. 공개 설정은 환경변수나 `.env`로 덮어쓰지 않으며, JSON 누락·형식 오류는 명시적으로 실패합니다. 설정을 바꾸면 해당 서버나 스크립트를 다시 실행합니다.

| 변경할 항목 | `config/settings.json`의 필드 |
| --- | --- |
| 서버 주소·자동 재시작 | `server_url`, `server_reload` |
| 메인 화면·API·문서·상태 경로 | `main_path`, `api_prefix`, `docs_path`, `health_path` |
| React UI 빌드 결과 위치 | `ui_export_directory` |
| Python 실행 파일 | `python_executable` |
| 전용 WSL 배포판·명령·Docker 소켓 | `runtime_distribution`, `runtime_wsl_executable`, `runtime_docker_host` |
| 런타임 설치·다운로드·이전 백업 경로 | `runtime_install_directory`, `runtime_download_directory`, `runtime_backup_directory` |
| 공식 Ubuntu 이미지·체크섬·Docker 저장소 | `runtime_rootfs_url`, `runtime_rootfs_checksum_url`, `runtime_docker_repository_url` |
| 런타임 설치·시작·Compose·종료 제한 시간 | `runtime_install_timeout`, `runtime_start_timeout`, `runtime_compose_timeout`, `runtime_shutdown_timeout` |
| PostgreSQL 접속·계정·이미지 | `postgres_*` |
| Qdrant 이미지·컨테이너 포트 | `qdrant_image`, `qdrant_container_port`, `qdrant_grpc_port`, `qdrant_grpc_container_port` |
| Qdrant 접속·컬렉션·벡터 | `qdrant_url`, `qdrant_collection`, `qdrant_vector_size`, `qdrant_distance` |
| 로컬 모델 경로·다운로드 버전 | `embedding_model`, `reranker_model`, `models_directory`, `model_revisions` |
| 로컬 추론 장치·입력 길이·배치 | `model_device`, `embedding_max_length`, `reranker_max_length`, `reranker_batch_size` |
| 시작 시 모델 워밍업 여부 | `model_warmup_on_start` |
| Markdown 보관·업로드·분할·색인 | `manuals_directory`, `manual_max_upload_bytes`, `manual_chunk_max_characters`, `manual_table_max_characters`, `manual_index_batch_size` |
| 폴더 문서 일괄 변환·등록 | `document_source_directory`, `document_markdown_directory`, `document_jsonl_directory`, `document_exports_manifest`, `document_excluded_directories`, `document_excluded_files` |
| 장비 목록 조회·자동 검색 후보·토큰·재검색 한도 | `rag_*` |
| 질의 용어 사전 경로 | `query_terms_path` |
| 대화 보관 수·유효 시간·후속 질문 재작성 한도 | `conversation_max_turns`, `conversation_ttl_seconds`, `conversation_rewrite_max_tokens` |
| 색인 점검 주기·동시 작업 잠금 제한 | `index_check_interval_seconds`, `index_lock_timeout_ms` |
| AI 제공자별 API 주소 | `openai_api_base_url`, `anthropic_api_base_url`, `gemini_api_base_url`, `nvidia_api_base_url` |
| 요청·연결 제한 시간 | `http_timeout`, `http_connect_timeout`, `llm_timeout`, `database_connect_timeout`, `qdrant_timeout` |

비밀값은 JSON에 넣지 않고 환경변수나 프로젝트 루트의 `.env`에 보관합니다. 사용하는 항목은 `DATABASE_PASSWORD`, `POSTGRES_ADMIN_PASSWORD`, `QDRANT_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `NVIDIA_API_KEY`, 기존 공통 키인 `LLM_API_KEY`이며, `.env`는 Git에 포함하지 않습니다. 같은 이름의 비밀 환경변수는 `.env`보다 우선합니다. 제공자별 키가 공통 키보다 우선하며, 공통 키는 `sk-ant-` 접두어이면 Claude, 그 외 `sk-` 접두어이면 OpenAI로 판별합니다. 접두어를 판별할 수 없으면 채팅 UI에서 제공자를 선택하고 키를 입력할 수 있습니다.

제공자·모델·추론 수준은 채팅 UI 또는 질문 요청에서 선택하므로 JSON을 편집하거나 서버를 재시작할 필요가 없습니다. UI에 입력한 API 키는 현재 브라우저 세션과 해당 API 요청에서만 사용하며 JSON·`.env`·대화 이력·로그·응답에 저장하거나 노출하지 않습니다. 환경변수나 `.env`의 등록 키를 바꾸었을 때는 서버를 다시 실행합니다.

PostgreSQL 전체 접속 문자열은 저장하지 않습니다. JSON의 접속 정보와 `DATABASE_PASSWORD`를 합쳐 실행 시 구성합니다. 기존 `DATABASE_URL`의 비밀번호는 `DATABASE_PASSWORD`로 이전했고, 기존 비밀번호와 API 키 값은 유지합니다.

Windows에서 WSL의 Compose를 실행할 때 필요한 값은 [WSLENV](https://learn.microsoft.com/en-us/windows/wsl/filesystems#share-environment-variables-between-windows-and-wsl-with-wslenv)로 전달합니다. 비밀번호·Qdrant 키는 환경변수로만 전달하며 명령 인자나 JSON, 콘솔 출력에 포함하지 않습니다. 프로젝트는 전용 배포판의 Docker 소켓을 명시적으로 사용하므로 Windows의 전역 Docker context를 바꾸지 않습니다.

## 데이터베이스 준비와 점검

일반 사용은 서버 실행기가 전용 런타임과 저장소 준비를 처리합니다. `compose.yaml`은 전용 WSL의 PostgreSQL과 Qdrant를 함께 구성합니다. 아래 개별 초기화·점검 명령도 프로젝트 루트의 CMD에서 사용합니다.

| 저장소 | 접속 설정 | 추가 설정 |
| --- | --- | --- |
| PostgreSQL | `postgres_host`, `postgres_port` | `postgres_database`, `postgres_user`, `postgres_image` |
| Qdrant | `qdrant_url` | `qdrant_collection`, `qdrant_vector_size`, `qdrant_distance` |

PostgreSQL 초기화와 시작은 다음 명령으로 실행합니다.

```cmd
python -m scripts.initialize_postgres
```

초기화 스크립트는 전용 런타임을 시작하고 JSON의 공개 설정을 Compose에 전달합니다. 관리자·앱 계정의 비밀번호가 없을 때만 `.env`의 `POSTGRES_ADMIN_PASSWORD`, `DATABASE_PASSWORD`를 준비한 뒤 접속과 계정을 확인합니다. 재실행 시 기존 비밀번호와 데이터를 유지합니다. 앱 계정에는 슈퍼유저·DB 생성·역할 생성·복제 권한을 부여하지 않습니다.

매뉴얼 등록, 대화 이력과 색인 상태용 테이블은 다음 명령으로 준비합니다.

```cmd
python -m scripts.initialize_manuals
```

초기화 스크립트는 다음 마이그레이션을 순서대로 적용합니다. 서버 실행기도 저장소를 준비한 뒤 이 마이그레이션을 적용합니다. HTTP 요청을 처리하는 도중에는 테이블을 자동 생성하지 않습니다.

| 파일 | 적용 내용 |
| --- | --- |
| [001_manuals.sql](migrations/001_manuals.sql) | 문서 정보 `manual_documents`와 분할 본문·출처 `manual_chunks` 생성 |
| [002_file_only_manuals.sql](migrations/002_file_only_manuals.sql) | 기존 제조사·장비 모델·언어 열의 필수 입력과 기본값 제약 제거 |
| [003_conversations.sql](migrations/003_conversations.sql) | 세션별 최근 대화를 보관하는 `conversation_sessions` 생성 |
| [004_index_state.sql](migrations/004_index_state.sql) | 색인 상태·활성 컬렉션과 문서별 현재 색인 JSONL 경로 관리 |
| [005_document_imports.sql](migrations/005_document_imports.sql) | 일괄 등록한 원본 폴더·문서 계열의 현재 문서 연결과 관리 여부 기록 |

기존 문서와 해당 열의 값은 보존합니다. 새 등록에서 추출한 메타데이터는 `manual_chunks.payload`의 JSONB에 보관하며 기존 단수형 문서 열에는 넣지 않습니다.

중지도 동일한 JSON 설정을 전달하는 스크립트를 사용합니다.

```cmd
python -m scripts.initialize_postgres --stop
```

PostgreSQL과 Qdrant 데이터는 전용 WSL의 Docker 영속 볼륨에 보관합니다. Windows의 설치 폴더에는 WSL 가상 디스크가 있고, 다운로드·백업과 함께 `data/` 아래에서 Git에 포함되지 않도록 관리합니다. 기존 볼륨의 DB 이름·계정·이미지를 JSON에서 바꿔도 데이터가 자동으로 이전되지는 않습니다.

Docker Desktop의 볼륨과 전용 런타임의 볼륨은 서로 다른 저장소입니다. 기존 데이터 이전 시에는 서버 쓰기를 중단하고 PostgreSQL·Qdrant를 정상 종료한 상태에서 볼륨을 백업한 뒤, 같은 버전의 이미지로 전용 런타임에 복원합니다. 백업은 `runtime_backup_directory`에 보관하고 원본 Desktop 볼륨은 유지합니다. 테이블별 행 수·내용 해시와 Qdrant의 컬렉션·포인트·payload·vector를 대조한 검증 결과를 백업 폴더에 보관합니다. 설치 스크립트를 실행하는 것만으로 원본 DB가 자동 복사되지는 않습니다.

2026-11-23에 전용 런타임으로 기존 데이터 이전을 완료했습니다. PostgreSQL의 매뉴얼 50개·청크 4,264개·원본 문서 연결 172개·대화 세션 0개·색인 상태 1행과 Qdrant 3개 컬렉션의 총 4,264포인트를 복원했습니다. [manifest.json](data/runtime-backups/20261123T080720919554Z/manifest.json)의 원본과 SQL 행 내용 및 Qdrant 컬렉션 설정·payload·vector 해시가 모두 일치하며, [migration-result.json](data/runtime-backups/20261123T080720919554Z/migration-result.json)의 `verified`가 `true`입니다.

원본 Docker Desktop의 LLMRAG PostgreSQL·Qdrant 컨테이너는 중지하고 원본 볼륨을 보존했습니다. 추가 복구용 PostgreSQL 논리 백업은 `data/runtime-backups/logical-20261123T075826Z/postgres.dump`, Qdrant 컬렉션별 스냅샷 3개는 `data/runtime-backups/qdrant-snapshots-20261123T080633Z/`에 보관합니다. 다른 프로젝트의 컨테이너는 이전 대상에 포함하지 않았습니다.

Qdrant 주소를 바꾸면 PostgreSQL의 활성 색인 키도 달라지므로, 기존 색인을 그대로 이어 사용할 이전에서는 `qdrant_url`을 유지합니다. 실제 데이터는 WSL 내부 Linux 파일 시스템의 볼륨에 두며 Windows 공유 폴더를 DB 데이터 디렉터리로 사용하지 않습니다.

Qdrant 주소·컬렉션·벡터 설정도 JSON에서 읽습니다. 인증을 사용하는 서버에 연결할 때만 `.env`에 `QDRANT_API_KEY`를 설정합니다. 두 저장소의 접속은 다음과 같이 점검합니다.

```cmd
python -m scripts.check_databases
```

Qdrant만 점검하거나 다른 서버에서 컬렉션을 처음 준비할 때는 다음 옵션을 사용합니다.

```cmd
python -m scripts.check_databases --qdrant-only
python -m scripts.check_databases --qdrant-only --initialize-qdrant
```

일반 점검은 DB의 활성 색인 포인터가 있으면 해당 물리 컬렉션을 확인합니다. `--qdrant-only`는 DB를 읽지 않고 JSON의 논리 컬렉션을 점검·준비하는 용도입니다.

`--initialize-qdrant`는 설정한 컬렉션이 없을 때만 생성하고 기존 컬렉션은 유지합니다. 먼저 PostgreSQL 테이블과 Qdrant 서버를 준비해야 하며, 질문·등록 요청은 아래의 자동 색인 점검을 거칩니다. 일반 답변도 PostgreSQL 대화·색인 상태 테이블과 AI 설정이 필요합니다. 등록 문서 유무는 PostgreSQL을 기준으로 판단하고, 문서가 있는 상태의 색인 누락·복구 실패를 일반 답변으로 대체하지 않습니다. `health_path`는 FastAPI 생존 상태만 확인합니다.

[app/services/indexing.py](app/services/indexing.py)는 질문과 파일 등록 전에 PostgreSQL에 확정된 문서·청크를 기준으로 색인을 점검합니다. Qdrant 주소와 JSON의 논리 컬렉션명 `qdrant_collection` 조합마다 현재 활성 물리 컬렉션과 설정 지문을 PostgreSQL에 보관합니다. 검색과 등록은 이 활성 컬렉션을 사용하며, PostgreSQL에 등록이 확정된 매뉴얼 ID로 검색 범위를 제한해 미확정·고아 포인트가 답변에 섞이지 않게 합니다.

설정 지문에는 임베딩 모델·revision, 임베딩 입력 토큰 길이, 일반 청크·표 분할 문자 한도, 벡터 차원·거리와 색인 형식이 포함됩니다. 지문이 같으면 PostgreSQL 청크 ID를 기준으로 벡터 존재 여부를 확인하고 누락된 벡터만 복구합니다. 색인 점검은 PostgreSQL에 없는 Qdrant 포인트를 자동 삭제하지 않습니다. 설정이 바뀌었거나 최초 색인의 상태를 확인할 수 없는 경우에는 새 세대를 구성합니다. 게시된 컬렉션의 벡터 계약이 저장된 설정과 다르면 오류로 알립니다.

재구축은 보관한 원본 Markdown의 무결성을 확인한 뒤 현재 토크나이저·분할 한도로 다시 청크를 만들고 메타데이터를 추출합니다. 새 청크 UUID, `chunks.<generation>.jsonl`과 고유한 새 물리 컬렉션을 생성하며, 벡터 검증을 마친 뒤 PostgreSQL 커밋으로 활성 컬렉션과 문서별 `index_jsonl_path`를 함께 전환합니다. 이전 컬렉션과 JSONL, 원본은 보존하므로 이전에 반환한 파일 경로도 유지됩니다.

| 설정 | 현재 값 | 역할 |
| --- | --- | --- |
| `index_check_interval_seconds` | `60` | 같은 지문의 전체 색인 점검 간격 |
| `index_lock_timeout_ms` | `5000` | 색인·등록 작업의 PostgreSQL 잠금 대기 제한 |

모델 등 지문에 해당하는 설정이 바뀌면 점검 간격을 기다리지 않고 재구축을 판단합니다. 등록 문서가 있는데 검색 색인이 비어 있으면 간격과 관계없이 즉시 다시 점검하고, 복구하지 못하면 일반 답변 대신 `503`으로 알립니다. 색인 점검·재구축과 등록·보상 삭제는 같은 PostgreSQL advisory 잠금을 사용해 동시에 상태를 바꾸지 않습니다. 처음 수행하는 질문·등록 요청은 복구를 기다릴 수 있고, 잠금이나 파일·DB·모델·Qdrant 처리 실패는 `503`으로 알립니다. 색인 점검 자체는 시작 시 백그라운드 작업을 실행하지 않고, 등록 문서가 없는 점검에서는 임베딩 모델을 읽지 않습니다. 복구 버튼이나 다른 UI 입력은 추가하지 않습니다.

재구축이 실패하면 활성 상태를 전환하지 않고 오류를 반환합니다. 실패한 세대의 미사용 파일·컬렉션도 남을 수 있으며 자동으로 삭제하지 않습니다. 사용 여부를 확인한 뒤 운영자가 별도로 정리해야 합니다.

등록 커밋의 응답이 끊기면 같은 잠금 아래에서 해당 문서의 SQL 보상을 시도합니다. 보상 결과도 확정하지 못하면 실제로 저장됐을 수 있는 원본·벡터를 보존하고 등록 ID가 포함된 오류를 반환합니다.

Qdrant에 문단·표 단위의 벡터를 저장할 때 각 포인트의 ID는 `chunk_id`로 사용할 UUID여야 합니다. payload에는 다음 출처 정보를 보관합니다.

| 필드 | 내용 |
| --- | --- |
| `manual_id` | 매뉴얼 UUID |
| `chunk_index` | 문서 안에서 0부터 시작하는 청크 순서. 기존 출처에 없으면 `null` |
| `title` | 문서명 |
| `page_number` | 명시한 원문 페이지 번호. 없으면 `null` |
| `section_path` | 상위 제목부터 현재 제목까지의 경로 |
| `line_start`, `line_end` | Markdown 원본의 1부터 시작하는 줄 범위 |
| `content` | 분할한 원문 본문 또는 Markdown 표 |
| `metadata` | 자동 추출한 제조사·로봇 모델·매뉴얼 버전 목록 |

벡터 차원은 JSON의 `qdrant_vector_size`와 임베딩 모델 출력이 일치해야 합니다. 현재 BGE-M3는 1024차원 벡터를 사용합니다. 새 JSONL·벡터 payload와 답변 출처에는 중첩된 `metadata`가 포함됩니다. 질문에 등록된 제조사·로봇 모델이나 명시적인 매뉴얼 버전 조건이 있으면 메타데이터 필터를 자동 적용하며, 해당 항목이 미확인이거나 없는 기존 문서도 검색 대상에 남깁니다. 장비·버전 검색 조건을 확인하지 못하면 전체 매뉴얼을 검색합니다. 선택된 근거의 메타데이터는 AI에 함께 전달해 제조사·모델·버전을 구분하도록 지시합니다.

저장된 원본과 최초 JSONL은 보존합니다. 메타데이터가 없는 기존 청크는 빈 목록으로 읽으며, 원본에서 색인을 재구축할 때는 메타데이터 추출도 다시 수행해 현재 검색용 청크에 반영할 수 있습니다.

## 현재 API와 UI

`app/main.py`가 JSON의 `main_path`에 `ui_export_directory`의 UI 빌드 결과를 연결하고, [ui-next/](ui-next/)의 React 화면이 채팅·매뉴얼 등록·세션 관리를 한 화면에서 제공합니다. 현재 설정은 `/`이므로 서버 주소로 접속하면 채팅 화면이 열립니다. UI 빌드 결과가 없으면 `run_server`가 시작 전에 빌드를 안내하고 서버를 실행하지 않습니다.

| 메서드 | 경로 | 동작 |
| --- | --- | --- |
| GET | `main_path` | 채팅·매뉴얼 등록·세션 관리를 제공하는 React 화면 |
| GET | `health_path` | 서버 생존 확인. DB·모델 연결은 검사하지 않음 |
| POST | `api_prefix` + `/manuals` | Markdown·PDF 파일을 변환해 JSONL로 만들고 DB·검색 색인 완료 후 `201` 반환 |
| GET | `api_prefix` + `/manuals/documents` | 등록되어 검색 대상에 포함된 매뉴얼을 최근 등록 순으로 반환 |
| GET | `api_prefix` + `/manuals/sources` | 데이터 폴더의 `.md` 파일을 이름 순으로 내용 해시 등록 여부와 함께 반환 |
| POST | `api_prefix` + `/manuals/import` | 데이터 폴더의 Markdown을 업로드 없이 같은 절차로 등록 후 `201` 반환 |
| GET | `api_prefix` + `/llm/providers` | 제공자 목록·등록 키 유무·초기 제공자 선택을 비밀값 없이 반환 |
| POST | `api_prefix` + `/llm/models` | 선택한 제공자의 키로 모델과 제공자별 지원 옵션을 조회 |
| POST | `api_prefix` + `/questions` | 매뉴얼 검색·답변 또는 매뉴얼 미등록 시 일반 답변 반환 |
| POST | `api_prefix` + `/conversations` | 쿠키와 무관한 새 대화를 시작할 빈 세션 식별자를 `201`로 발급 |
| GET | `api_prefix` + `/conversations` | 보관 기간이 남은 대화 세션을 최근 갱신 순으로 요약 반환 |
| GET | `api_prefix` + `/conversations/{session_id}` | 한 세션의 원질문·독립 질문·답변 이력을 저장 순서대로 반환 |
| DELETE | `api_prefix` + `/conversations/{session_id}` | 세션 이력을 삭제하고 `204` 반환 |
| GET | `api_prefix` + `/equipment` | 게시된 검색 색인의 메타데이터에서 확인한 제조사·로봇 모델 목록 반환 |

위 화면 경로는 `main_path` 설정을 따릅니다. 설정한 `docs_path`에서 API 요청 형식을 확인하고 **Try it out**으로 호출할 수 있습니다. 업로드 예시는 [manual.md](examples/manual.md), 질문 JSON 예시는 [question.json](examples/question.json)에 있습니다.

UI는 접속한 서버 주소로 API를 호출합니다. 설정 모달의 **AI 연결 탭**에서 **AI 제공자 선택 → API 키 입력 → 연결 → 모델·추론 수준 선택** 순서로 연결한 뒤 질문을 보냅니다. 등록된 키가 있으면 해당 제공자에 등록 키 표시를 하고, 키 입력란을 비워 두면 등록 키로 연결합니다. 키는 비밀번호 입력란으로 받으며 이 브라우저 세션에서만 사용됩니다. 제공자나 입력 키를 바꾸면 이전 연결과 선택한 모델·추론 수준을 초기화하고 다시 연결합니다. 추론 수준의 **자동 (모델 기본값)**은 요청에서 해당 옵션을 생략하며, 지원하지 않는 모델에는 추론 수준 선택을 비활성화합니다. 일반 답변이면 등록된 매뉴얼 없이 생성한 답변임을 알립니다. **매뉴얼 등록 탭**은 데이터 폴더(`document_markdown_directory`)의 `.md` 파일을 목록으로 보여 주고 등록되지 않은 파일만 클릭해 등록할 수 있게 하며, 이미 등록된 파일은 **등록됨**으로 표시해 다시 색인하지 않습니다. 파일을 직접 올릴 때는 UTF-8 `.md` 파일 또는 텍스트를 추출할 수 있는 `.pdf` 파일 하나를 받으며 문서명·제조사·장비 모델·언어 입력란이 없습니다. PDF는 페이지 출처·표를 추출한 Markdown으로 변환한 뒤 같은 절차로 등록하고, 스캔·이미지·암호 PDF는 422 안내로 거부합니다. 문서명은 확장자를 제외한 파일명으로 자동 생성합니다. API도 `multipart/form-data`의 `file` 필드만 사용하며, Markdown에 front matter가 필요하지 않습니다.

질문 요청은 필수 `question`과 선택 항목 `llm`, `session_id`를 받습니다. `{"question": "통신 설정에 필요한 파라미터를 알려줘."}`처럼 `llm`을 생략하면 등록 키로 제공자를 선택하고 조회한 첫 모델과 모델 기본 추론 수준을 사용합니다. Claude 모델 목록은 Sonnet을 먼저 보여 줍니다. `llm`을 지정하면 해당 질문의 후속 질문 재작성·입력 토큰 계산·근거 판단·답변 생성에 동일한 선택을 적용하며, 다른 사용자나 서버 전체의 설정을 바꾸지 않습니다. 요청 예시는 아래 AI 선택 절을 참고하세요.

서버가 질문에서 제조사·로봇 모델과 명시한 매뉴얼 버전을 확인해 검색 조건을 정하며, 별도의 장비·버전 검색 조건과 검색 방식 지정 필드는 받지 않습니다. 응답의 `answer`는 답변, `answer_mode`는 `manual` 또는 `general`, `sources`는 `metadata`와 `chunk_index`를 포함한 실제 인용 매뉴얼 출처, `session_id`는 답변이 저장된 대화 세션 식별자입니다. 청크 순서가 없는 기존 출처의 `chunk_index`는 `null`입니다. 일반 답변은 `answer_mode: "general"`, `sources: []`로 반환합니다. 매뉴얼이 등록되어 있으면 `manual` 방식으로 검색하며, 질문의 근거가 부족하다는 이유로 일반 답변을 생성하지 않습니다. 사용할 버전이나 상충하는 절차를 확인해야 할 때도 같은 답변 영역과 `answer` 필드에 확인 질문을 표시하고 관련 실제 출처를 함께 반환합니다.

대화 세션은 질문 API가 자동 발급하는 `llmrag_session` UUID 쿠키로 구분합니다. 쿠키는 `HttpOnly`, `SameSite=Lax`를 사용하고 경로는 `api_prefix` + `/questions`이며, HTTPS 요청에서는 `Secure`를 적용합니다. 쿠키의 `Max-Age`는 `conversation_ttl_seconds`를 따릅니다. 쿠키는 읽을 수 없는 클라이언트를 위해 질문 본문에도 선택적 `session_id`를 받으며, 본문 식별자가 쿠키보다 우선하고 응답 본문의 `session_id`와 갱신된 쿠키에 동일하게 반영합니다. UI는 세션마다 서버 세션 식별자를 묶어 본문으로 전달하므로 사이드바의 세션 전환·삭제가 서버 대화와 동기화됩니다. API를 직접 호출할 때는 쿠키를 보관하거나 본문에 `session_id`를 지정해야 대화가 이어집니다.

최근 대화는 서버의 `conversation_sessions`에 저장하므로 같은 유효 쿠키나 본문 식별자로 요청하면 서버 재시작 후에도 이어집니다. 새 브라우저에서 접속하거나 쿠키가 사라지면 별도 대화로 시작합니다. 유효 시간은 마지막으로 답변을 성공적으로 저장한 시점부터 계산하며, 만료된 이력은 요청 처리 중 정리합니다. 알 수 없거나 만료된 세션은 새 UUID로 바꾸어 이전 맥락 없이 시작합니다. `GET api_prefix/conversations`는 보관 기간이 남은 세션을 `session_id`, `title`(첫 질문), `turn_count`, `updated_at`로 요약해 최근 갱신 순으로 반환하고, `GET`·`DELETE api_prefix/conversations/{session_id}`로 이력 조회와 삭제를 처리합니다. 없거나 만료된 세션을 조회·삭제하면 `404`를 반환합니다.

| 상태 | 의미 |
| --- | --- |
| `200` | 매뉴얼 답변·확인 질문·근거 부족 안내 또는 등록 문서가 없을 때 일반 AI 답변 |
| `201` | 원본·JSONL·PostgreSQL 저장과 Qdrant 색인 완료 |
| `409` | 같은 Markdown 원문이 이미 등록됨 |
| `413` | 매뉴얼 파일이 업로드 크기 한도를 초과함 |
| `422` | 요청 형식·모델·추론 수준·파일 인코딩·분할 한도 오류 또는 질문 입력 토큰 한도 초과 |
| `501` | 필요한 추론 의존성이 미설치된 경우 등 미구현 기능 |
| `502` | AI 모델 목록 조회·생성 API 호출·응답 처리 실패 |
| `503` | 파일·DB·검색 저장소·로컬 모델 장애 또는 필요한 실행 설정 누락 |

## 폴더 문서 일괄 변환과 등록

`config/settings.json`의 `document_source_directory`를 조사해 PDF·Markdown·TXT·XLSX·CSV를 읽고, ZIP·7z·TAR·TGZ 내부의 같은 문서 형식도 확인합니다. 특정 제조사나 문서명을 코드에 지정하지 않습니다. 프로그램 라이브러리, 실행 로그, 기본 설정과 테스트 자료는 `document_excluded_directories`의 디렉터리 이름으로 제외합니다. 제외한 파일도 목록과 사유를 기록합니다.

모든 문서를 먼저 Markdown으로 변환하고 중복·이전판을 정리한 다음, 선택한 문서 전체의 JSONL을 준비합니다. 이후에 PostgreSQL 저장과 Qdrant 검색 색인을 처리합니다. 일괄 처리에는 AI API를 호출하지 않으며 설정한 로컬 임베딩 모델과 토크나이저를 사용합니다. 최초 등록 전에는 위의 DB 초기화와 테이블 준비를 완료해야 합니다.

대량 등록은 정규 문서·청크와 색인 포인터를 먼저 PostgreSQL에 확정한 뒤 누락 벡터를 생성합니다. 색인 도중 실패하면 DB 보관과 색인 미완료를 구분해 오류로 알리며, 같은 입력을 재실행하면 이미 완료된 벡터를 재사용합니다. 일괄 등록의 마지막 단계에서는 같은 잠금 안에서 활성 컬렉션의 DB에 없는 문서 벡터도 정리합니다. 일반 질문·업로드의 색인 점검은 이 일괄 정리를 수행하지 않습니다.

```cmd
python -m scripts.import_documents
```

현재 관리 폴더는 프로젝트 루트 아래에 있으며 위치는 JSON 설정으로 변경합니다.

```text
documents/
  markdown/
    <문서계열>-<내용해시>.md
    manifest.json
  jsonl/
    <문서계열>-<내용해시>.jsonl
    import_report.json
  application_exports.json
```

`manifest.json`에는 원본 상대경로와 압축 내부 경로, 원본·본문 해시, 추출 페이지 수, 텍스트가 없는 페이지, 선택·중복·이전판·실패·제외 사유를 보관합니다. Markdown에는 `<!-- page: N -->`으로 PDF 페이지 출처를 기록하고 표와 모든 XLSX 시트의 셀을 읽습니다. 추출되지 않은 이미지의 의미를 텍스트로 생성하지 않습니다. 이미지로만 된 문서는 OCR이 필요하다는 실패 사유를 기록합니다.

Adobe 텍스트 내보내기의 구분이 원본 페이지와 일치하는지 확인하지 못했다면 `export-segment`만 기록하고 페이지 번호는 비워 둡니다. PDF 글꼴에서 읽을 수 없는 사설 영역 문자가 남으면 등록을 보류합니다. 표준 Symbol 글머리표는 복원하고, 나머지는 실제 페이지 이미지의 로컬 OCR로 보완합니다. [document_ocr.py](app/services/document_ocr.py)의 `ocr_image()`는 인식 원문·좌표·신뢰도를 반환하며 낮은 신뢰도의 줄도 버리지 않습니다. OCR 모델 경로·검토 기준·CPU 스레드 수는 `document_ocr_*` 설정에서 관리합니다.

내용이 같은 파일은 하나만 선택합니다. 파일명과 문서 앞부분에서 확인한 숫자 버전으로 동일 계열을 비교하므로 `2.15`가 `2.9`보다 최신입니다. 언어와 장비 모델은 계열 이름에 유지합니다. Markdown·TXT·PDF 등 형식이 다른 문서는 본문이 동일할 때만 중복으로 합칩니다. 압축 파일과 해제 폴더에서 원본 상대경로와 형식이 같으면 최신 수정 문서를 선택하며, 동일 계열인지 확정할 수 없는 문서는 출처를 구분해 보존합니다. 버전 이력을 별도 등록하지 않습니다. 재실행하면 동일 원문은 DB 등록을 건너뛰고, 같은 원본 폴더·계열의 문서가 바뀌었으면 일괄 관리하던 이전 문서만 교체합니다. 별도로 업로드한 문서와 다른 원본 폴더의 문서는 유지합니다.

변환과 JSONL만 준비하거나, 관리 중인 Markdown을 수정한 뒤 원본을 다시 변환하지 않고 등록할 수 있습니다.

전체 준비·등록에 성공하면 이전 실행이 기록한 JSONL 중 현재 문서에 쓰이지 않는 파일만 정리합니다. 다른 개인 파일은 유지하며, 실패한 실행의 파일과 소유 기록은 다음 성공까지 보존합니다.

```cmd
python -m scripts.import_documents --convert-only
python -m scripts.import_documents --register-only
```

보호 문서는 권한이 있는 Adobe·Excel에서 열어 텍스트나 읽을 수 있는 문서로 내보낸 후 UTF-8 Markdown으로 정리합니다. `document_exports_manifest`가 가리키는 JSON에는 원본 폴더 기준 상대경로 또는 원본 절대경로를 키로, 내보낸 Markdown 경로를 값으로 기록합니다. 값의 상대경로는 프로젝트 루트를 기준으로 해석합니다. PDF의 페이지를 확인했다면 내보낸 Markdown에 페이지 표식도 기록합니다.

```json
{
  "Files/manual.pdf": "documents/exports/manual.md",
  "Files/inventory.xlsx": "documents/exports/inventory.md"
}
```

이 연결은 보호 원본의 경로와 해시를 유지하면서 앱에서 읽은 본문을 변환 입력으로 사용합니다. 다른 매핑 파일은 `--overrides`로 지정할 수 있습니다. 파일을 읽거나 내보내지 못하면 성공으로 처리하지 않습니다.

자동 내보내기 파일명에는 원본 SHA-256을 사용합니다. 원본이 바뀌었는데 이전 해시의 내보내기 자료가 연결되어 있으면 다시 내보내도록 오류를 기록합니다.

Windows에서 Word·Excel로 열 수 있는 보호 TXT·Markdown·CSV·XLSX는 숨김 Office COM으로 먼저 내보낼 수 있습니다. 원본 폴더와 제외 디렉터리 설정을 그대로 사용하며, `BMS DocuRay` 보호 헤더가 있는 비PDF만 처리합니다.

```cmd
python -m scripts.export_office_documents
python -m scripts.import_documents
```

이 명령은 새로 만든 Word·Excel 인스턴스에서 읽기 전용으로 열어 본문과 모든 시트의 셀을 `documents/application_exports/`의 Markdown에 보관하고, 기존 PDF 연결을 유지하여 `document_exports_manifest`에 병합합니다. Word로 PDF를 직접 열지 않습니다. 문서별 성공·실패는 같은 폴더의 `office_export_report.json`에서 확인합니다. PowerShell 실행 경로와 대기 제한은 `office_powershell_executable`, `document_export_timeout_seconds` 설정으로 관리합니다.

```cmd
python -m scripts.import_documents --overrides documents/application_exports.json
```

변환에 실패한 문서가 있으면 준비 가능한 Markdown·JSONL과 실패 보고서를 남기고 DB 등록을 보류합니다. 일부 문서만 등록할 때는 `--allow-partial`을 명시합니다. 보고서의 상태도 `registered_partial`로 남으며, 완료 결과에는 등록·건너뜀·교체 문서 수와 실제 DB 청크 수를 기록합니다.

```cmd
python -m scripts.import_documents --allow-partial
```

`--convert-only`와 `--register-only`는 함께 사용할 수 없습니다. `--register-only`도 기존 manifest의 변환 실패를 확인하므로 일부 등록에는 같은 옵션이 필요합니다. 관리 Markdown을 편집했다면 `--register-only`를 사용합니다. 일반 실행은 원본에서 Markdown을 다시 변환합니다.

## Markdown 원본과 JSONL 등록

1. 복사한 원문을 UTF-8 `.md` 파일로 저장합니다. 제목은 `#`, `##` 등으로, 표는 Markdown 표로 정리합니다.
2. UI의 설정 모달에서 **매뉴얼 등록 탭**으로 이동해 파일을 선택하면 등록이 진행됩니다. API로 호출할 때는 `api_prefix` + `/manuals`에 `multipart/form-data`의 `file` 하나만 전달합니다. 파일명에서 문서명을 만들므로 별도 문서 정보는 입력하지 않습니다.
3. 서버가 제조사·로봇 모델·매뉴얼 버전을 추출하고, 제목 경로·줄 범위·페이지 표식을 기록하면서 문단·표·코드·목록 단위로 나눕니다. 같은 절과 페이지의 연속 문단을 함께 처리해 짧은 문장에도 문맥을 보존합니다. 긴 본문과 코드는 한도에 맞게 나누고, 나눈 표에는 헤더를 반복합니다.
4. 추출한 `metadata`를 각 청크에 붙여 원본 `source.md`와 청크별 `chunks.jsonl`을 보관하고 PostgreSQL에 문서·본문을 저장합니다. 로컬 임베딩을 생성해 Qdrant에 같은 청크 정보를 배치로 색인합니다.
5. 모두 완료되면 `201`과 `manual_id`, `page_count`, `chunk_count`, `source_path`, `jsonl_path`, `metadata`를 반환합니다. 이후 채팅 화면에서 질문하면 등록한 매뉴얼을 포함해 검색합니다.

보관 위치는 JSON의 `manuals_directory`이며 현재는 프로젝트의 `data/manuals`입니다.

```text
data/manuals/
  <manual_id>/
    source.md
    chunks.jsonl
    chunks.<generation>.jsonl
```

응답의 `source_path`, `jsonl_path`는 `manuals_directory` 기준 상대경로입니다. 등록 시 반환한 경로와 원본·최초 JSONL은 이후에도 유지합니다. 색인 재구축으로 만든 세대별 JSONL은 별도 파일에 기록하고, 현재 검색에 사용하는 경로는 PostgreSQL 문서의 `index_jsonl_path`에 보관합니다. 등록 중 실패하면 해당 등록의 정리 절차를 거쳐 오류를 반환합니다.

JSONL은 한 줄에 `ManualChunk` 하나를 저장합니다. `content`의 줄바꿈은 JSON 이스케이프로 기록하고 한국어는 그대로 보존합니다. 각 레코드는 문서·청크 UUID, 문서 정보, `content`, `section_path`, `line_start`, `line_end`, `page_number`와 다음 필드를 가집니다.

| 필드 | 내용 |
| --- | --- |
| `chunk_index` | 0부터 시작하는 청크 순서. 새 등록의 `ManualChunk`에는 필수 |
| `block_type` | `text`, `table`, `code`, `list` |
| `source_filename` | 업로드한 원본 파일의 이름 |
| `metadata` | 문서에서 추출해 모든 청크에 공통으로 붙인 메타데이터 |

`metadata`는 다음 목록을 가집니다. 여러 모델을 설명하는 매뉴얼은 `robot_models`에 모델을 모두 보관하며, 확인할 수 없는 항목은 `[]`로 남깁니다.

| 필드 | 내용 |
| --- | --- |
| `manufacturers` | 문서에 명시된 제조사 목록 |
| `robot_models` | 문서에 명시된 로봇 모델 목록 |
| `manual_versions` | 문서에 명시된 매뉴얼 버전 목록 |

예시 파일 [manual.md](examples/manual.md)의 메타데이터는 다음과 같습니다.

```json
{
  "manufacturers": ["Example Robotics"],
  "robot_models": ["SAMPLE-100", "SAMPLE-200"],
  "manual_versions": ["1.0"]
}
```

[app/services/manual_metadata.py](app/services/manual_metadata.py)가 문서 제목·본문의 명시적인 항목명과 값을 읽습니다. 일반 문단, 제목, 키와 값으로 구성한 Markdown 표를 처리하고 코드 블록은 추출 대상에서 제외합니다. 예를 들어 `Manufacturer: Example Robotics`, `Robot models: SAMPLE-100, SAMPLE-200`, `Manual version: 1.0`처럼 적힌 정보를 읽습니다. 모델·버전은 쉼표·세미콜론·`、`로 나눈 복수 값을 처리하고 대소문자만 다른 중복 값은 합칩니다. 제조사명의 쉼표는 `Example Robotics, Inc.`처럼 이름의 일부로 보존하므로 복수 제조사는 세미콜론·`、` 또는 반복된 항목으로 구분합니다. 공백과 `/`는 모델명 일부일 수 있어 구분자로 사용하지 않습니다.

파일명은 `manufacturer=Example Robotics__robot_models=SAMPLE-100,SAMPLE-200__manual_version=1.0.md`처럼 항목명을 명시한 부분만 추출합니다. 임의의 파일명이나 본문 속 브랜드 언급에서 제조사·모델을 추측하지 않습니다. 이 처리는 규칙 기반이므로 정보가 자연어로만 표현된 매뉴얼은 미확인 목록이 남을 수 있습니다. 별도 입력란이나 front matter, 외부 AI 호출은 필요하지 않으며 새 등록과 원본에서의 색인 재구축에 적용됩니다.

원문 페이지를 알고 있으면 해당 내용 앞에 `<!-- page: 12 -->`처럼 표시합니다. 표식이 없으면 `page_number`는 `null`, `page_count`는 `0`이며 제목 경로와 줄 번호를 출처로 사용합니다. PDF 페이지를 임의로 추정하지 않습니다.

| 설정 | 현재 값 | 역할 |
| --- | --- | --- |
| `manual_max_upload_bytes` | `134217728` | 파일 크기 한도 128 MiB |
| `manual_chunk_max_characters` | `1000` | 일반 본문 분할 문자 한도 |
| `manual_table_max_characters` | `1800` | 헤더를 포함한 표 분할 문자 한도 |
| `manual_index_batch_size` | `8` | Qdrant에 저장할 배치 크기 |

문자 한도와 함께 특수 토큰을 포함한 실제 임베딩 입력의 `embedding_max_length` 한도도 검사합니다. 현재는 512토큰입니다. 긴 본문과 코드는 모든 문자를 보존해 여러 청크로 나누고 각 조각의 원본 줄 위치를 기록합니다. 표의 한 행을 온전히 처리할 수 없으면 전체 요청을 `422`로 거부합니다. 이 과정은 로컬 모델을 사용하며 GPT를 호출하지 않습니다.

## 자동 검색과 답변

최근 대화가 있는 질문은 먼저 선택한 AI 제공자에게 JSON 형식으로 재작성을 요청해, 이전 맥락 없이도 이해할 수 있는 독립 질문으로 바꿉니다. 예를 들어 앞서 `SAMPLE-100`의 통신을 물었다면 `그 설정값은?`을 해당 장비와 주제가 드러나는 질문으로 바꾸어 장비 식별·검색에 사용합니다. 재작성 지시에는 현재 질문이 명시한 장비와 주제 전환을 우선하도록 포함합니다. 이력이 없는 첫 질문은 이 추가 AI 호출을 생략합니다.

1. PostgreSQL의 등록 문서와 활성 색인을 점검·복구합니다. 등록 문서가 없으면 질문·지시문의 입력 토큰 한도를 검사한 뒤 일반 텍스트 답변을 생성합니다. 이때 로컬 임베딩·재정렬 모델은 사용하지 않습니다. 문서가 있는데 색인을 사용할 수 없으면 `503`을 반환합니다.
2. 등록된 매뉴얼이 있으면 Qdrant 메타데이터에서 제조사·로봇 모델 목록을 읽고 질문에 명시된 이름을 확인합니다. 버전임을 명시한 표기가 있으면 해당 매뉴얼 버전도 검색 조건에 반영합니다. 확인한 조건이 없으면 전체 매뉴얼을 검색 대상으로 삼습니다.
3. 질문에 `P100`, `E123`, `SRVO-001` 같은 식별자가 있으면 정확히 포함한 청크를 찾습니다. 로컬 BGE-M3 벡터 검색 결과와 합치고 청크 UUID 중복을 제거하며, 두 검색 결과를 합친 후보 수에 기존 한도를 적용합니다.
4. BGE 재정렬 모델이 질문과 합친 후보 본문을 비교합니다. 관련도 기준을 통과한 근거를 높은 점수부터 검토합니다.
5. 관련 근거와 같은 문서·절의 이웃 청크를 조건에 맞게 추가합니다. 선택한 제공자의 토큰 계산 API로 이웃 본문과 질문·지시문·출처를 포함한 전체 프롬프트의 입력 토큰을 다시 계산하여 한도 안에 근거를 담습니다.
6. 설정한 모델에 JSON 형식으로 근거 충분성, 답변과 출처를 요청합니다. 근거가 부족하면 남은 한도 안에서 추가 검색어 또는 원래 질문으로 다시 검색합니다.
7. 같은 계열의 여러 버전 중 대상을 정해야 하거나 실제 근거의 내용이 상충하면 관련 출처와 확인 질문을 반환합니다. 충분하고 일관된 근거가 있으면 답변과 인용 출처를 반환하며, 검색 한도에 도달해도 근거가 부족하면 그 상태를 안내합니다.

[app/services/equipment.py](app/services/equipment.py)는 등록된 `metadata.manufacturers`와 `metadata.robot_models`의 이름을 질문과 비교합니다. 영문 대소문자를 구분하지 않고 등록된 표기를 그대로 찾되, 다른 영문·숫자 식별자의 일부가 된 경우는 제외합니다. 예를 들어 등록 모델 `SAMPLE-100`은 `sample-100의 통신 설정`에서 확인할 수 있지만 `SAMPLE-1000`에서는 선택하지 않습니다. 등록되지 않은 이름이나 별칭을 추측하지 않으며, 모델만 명시한 질문에서 제조사를 임의로 추가하지 않습니다.

제조사와 모델을 모두 식별하면 두 조건을 함께 적용합니다. 각 조건은 식별한 값 중 하나와 일치하거나 해당 항목이 빈 목록·누락인 청크를 허용하므로, 메타데이터가 없는 기존 문서도 검색 대상에 남습니다. 추가 검색에도 처음 확인한 장비·버전 조건을 유지하면서 이미 찾은 청크 ID를 제외합니다.

[app/services/versions.py](app/services/versions.py)는 `버전 1.0`, `v1.0`, `version 1.0`, `rev.a`처럼 버전임을 명시한 표기만 검색 조건으로 사용합니다. 단순 설정값 `1.0`만으로는 버전을 선택하지 않습니다. 버전 조건도 일치하는 등록 표기와 미확인 목록·누락 항목을 함께 허용하며, 질문의 대소문자 차이를 처리하고 필터에는 실제 저장된 표기를 사용합니다. 등록되지 않은 버전을 지정해도 이미 알려진 다른 버전을 대신 선택하지 않습니다. 버전을 명시하지 않은 질문에 최신 버전을 자동 선택하지 않습니다.

검색 근거에 같은 계열의 서로 다른 문서 버전이 있고 사용할 버전이 정해지지 않았으면, 해당 계열의 실제 출처를 보여 주며 어느 버전을 사용할지 묻습니다. 같은 계열은 장비 메타데이터가 같고 `operation_v1.0`이나 `operation__manual_version=1.0`처럼 명시한 버전 꼬리·키 구간을 제외한 제목이 같은 문서들로 판단합니다. 서로 다른 매뉴얼 UUID에 서로 다른 확인된 버전이 있어야 하며, 계열을 확인할 수 없거나 한 문서가 여러 버전을 함께 설명하는 경우에는 이 자동 확인을 적용하지 않습니다. 같은 장비의 안전 매뉴얼과 운전 매뉴얼은 제목의 주제가 다르므로 동일 계열로 묶지 않습니다. 두 버전 비교를 명시한 질문은 지정한 버전들을 함께 검색하고 차이를 구분하도록 AI에 지시합니다.

버전 선택 문제와 별개로, 선택된 근거가 하나의 조치 절차에 대해 서로 다른 내용을 제시하면 AI가 확인 질문과 상충하는 출처 ID를 함께 반환하도록 지시합니다. 내부 `RAGDecision`의 선택적 필드 `clarification`, `conflict_source_ids`로 이를 처리하며, 상충 출처는 실제 AI에 전달한 근거 중 서로 다른 ID가 최소 두 개여야 합니다. 유효하지 않거나 전달하지 않은 출처를 지정하면 `502`로 알립니다. 공개 `QuestionResponse`의 필드와 질문 JSON, UI 입력은 유지합니다.

장비 목록은 JSON의 `rag_catalog_batch_size`만큼 나누어 끝까지 조회하며 이 값은 검색 후보 수 한도와 별개입니다.

[app/services/keyword_search.py](app/services/keyword_search.py)는 영문과 숫자를 모두 포함한 식별자를 질문에서 추출해 Qdrant payload의 `content`와 `section_path`를 조회합니다. 식별자 내부의 `-`·`_`는 유지하고, 이미 식별한 장비명은 코드 후보에서 제외합니다. 식별자는 대소문자를 구분하지 않고 경계를 확인해 비교하므로 `P100`이 `P1000`이나 `P100-A`에 부분 일치하지 않습니다. 여러 식별자가 있으면 서로 다른 식별자와 많이 일치하는 청크를 먼저 담습니다. 코드·파라미터 식별자가 없는 질문은 이 조회를 생략하고 벡터 검색을 사용합니다.

[app/services/query_expansion.py](app/services/query_expansion.py)는 질의 용어 사전(`query_terms_path`, 기본 `config/query_terms.json`)으로 사용자 표현을 매뉴얼 쪽 용어로 확장해 어휘 간극으로 인한 검색 누락을 줄입니다. 예를 들어 사전에 `"safeplc": ["safety PLC", "safety controller"]`가 있으면 SafePLC라고 쓴 질문에서도 safety PLC 본문을 정확 검색으로 찾고, 밀집 검색 질의에도 확장 용어를 덧붙입니다. 사전이 없거나 형식이 깨지면 경고 후 확장 없이 진행하며, 키는 대소문자를 구분하지 않고 질문에 등장할 때만 동의어를 덧붙입니다.

정확 검색과 벡터 검색은 같은 장비 범위와 기존 청크 ID 제외 조건을 사용합니다. 정확 검색 결과부터 후보에 담고 벡터 결과를 합치며, 중복을 제거한 후보 모두에 같은 재정렬·입력 토큰 한도를 적용합니다. 이 처리는 식별자 일치 검색이며 범용 BM25 검색이나 희소 모델은 사용하지 않습니다. 추가 의존성이나 화면의 검색 설정은 필요하지 않습니다.

정확 검색 결과 수는 후보 한도로 제한하지만, 일치하는 청크를 찾으려면 대상 payload를 페이지 단위로 조회하므로 최악의 경우 대상 청크 수에 비례하는 비용이 듭니다. 결과 수 제한이 payload 전체 조회를 방지하는 것은 아니므로 문서가 많아지면 실제 검색 시간을 확인해야 합니다.

[app/services/context.py](app/services/context.py)의 `expand_neighbors()`는 재정렬한 근거를 기준으로 같은 `manual_id`·`section_path`에 속한 앞뒤 청크를 조회합니다. 제조사·모델·매뉴얼 버전 목록이 대소문자와 순서를 제외하고 모두 같은 이웃을 기준 근거 뒤에 배치하고 청크 UUID 중복을 제거합니다. `chunk_index`가 없는 기존 근거는 순서를 추측하지 않고 이웃 확장을 생략합니다. 질문 입력이나 UI 설정은 추가하지 않습니다.

현재는 기준 청크 앞뒤 한 개 범위에서, 확장하는 이웃을 최대 8개까지 추가하며 `rag_max_candidates`의 남은 한도도 함께 지킵니다. 이웃을 포함한 전체 프롬프트로 입력 토큰 한도를 다시 검사하므로 실제 전달되는 근거 수는 더 적을 수 있습니다. 표는 업로드할 때 헤더를 반복해 분할하며, 검색 시 조건에 맞는 이웃을 추가해 인접한 행이나 설명을 함께 볼 수 있게 합니다. 이웃 범위와 후보·토큰 한도가 있으므로 분할된 표 전체를 항상 전달하는 것은 아닙니다.

현재 JSON에 지정한 한도는 다음과 같습니다. 한 번에 가져오는 후보 수와 전체 후보 한도는 최종 출처 개수를 의미하지 않습니다.

| 설정 | 현재 값 | 역할 |
| --- | --- | --- |
| `rag_catalog_batch_size` | `256` | 장비 목록·식별자 정확 검색의 Qdrant payload 조회 배치 크기 |
| `rag_candidate_limit` | `20` | 한 번에 합칠 정확 검색·벡터 검색의 최대 후보 수 |
| `rag_max_candidates` | `60` | 이웃 확장을 포함해 한 질문에서 사용할 최대 후보 수 |
| `rag_neighbor_window` | `1` | 기준 청크 앞뒤에서 조회할 청크 순서 범위 |
| `rag_neighbor_limit` | `8` | 한 번의 근거 확장에서 추가할 최대 이웃 청크 수 |
| `rag_min_relevance_score` | `0.0` | 재정렬 후 사용할 최소 점수. 기본은 점수로 제외하지 않음 |
| `rag_max_input_tokens` | `6000` | 전체 프롬프트의 최대 입력 토큰 |
| `rag_max_output_tokens` | `4096` | AI 최대 출력 토큰 |
| `rag_max_additional_searches` | `2` | 최초 검색 이후 추가 검색 횟수 |

후보·토큰·횟수 제한은 서버가 적용하고, LLM은 전달된 근거가 충분한지 판단합니다. 재정렬 점수는 근거의 신뢰 확률이 아니므로 기본값은 순서만 활용하며, 점수 기준을 높이려면 실제 문서로 먼저 검증합니다. 매뉴얼 답변과 일반 답변 모두 입력 토큰 계산과 답변 생성에 선택한 제공자의 외부 API를 사용합니다. Qdrant 연결·인증 장애는 일반 답변으로 대체하지 않고 `503` 오류로 알립니다. UI 요청 제한 시간은 `http_timeout`의 300초, 개별 AI 호출 제한 시간은 `llm_timeout`의 60초로 설정되어 있습니다.

대화 이력은 다음 설정으로 제한합니다. 한 턴은 사용자 질문과 완료된 답변 한 쌍이며, 재작성한 질문과 인용 출처의 메타데이터도 함께 보관합니다.

| 설정 | 현재 값 | 역할 |
| --- | --- | --- |
| `conversation_max_turns` | `6` | 세션별로 보관할 최근 대화 턴 수 |
| `conversation_ttl_seconds` | `86400` | 마지막 성공한 답변 저장 후 대화 맥락의 유효 시간, 현재 24시간 |
| `conversation_rewrite_max_tokens` | `256` | 후속 질문 재작성의 최대 출력 토큰 수 |

후속 질문 재작성에도 `rag_max_input_tokens`를 적용하며 입력이 크면 오래된 대화부터 이번 요청의 맥락에서 제외합니다. 필수 질문과 지시문도 한도에 들어가지 않으면 `422`로 알립니다. 재작성·답변 생성 실패 시 해당 질문과 답변을 새 턴으로 저장하거나 쿠키 유효 시간을 갱신하지 않습니다. 같은 세션의 동시 요청은 PostgreSQL 행 잠금(`FOR UPDATE`)으로 이력 갱신 순서를 지키며, 대화 DB 처리 실패는 `503`으로 전달합니다. 이력이 있는 요청은 재작성과 그 입력 토큰 계산을 위해 추가 AI 호출이 발생합니다.

## AI 제공자·모델 선택과 호출

[app/services/llm.py](app/services/llm.py)가 등록된 키 또는 질문의 `llm` 선택을 확인하고 해당 제공자의 생성·입력 토큰 계산 함수를 호출합니다. 메시지와 응답은 공통 형식을 사용하고, 제공자별 옵션은 별도로 검증합니다.

- `LLMMessage`: `system`, `user`, `assistant` 역할과 메시지 본문
- `LLMRequest`: 메시지 목록, 최대 출력 토큰 수와 텍스트·JSON 응답 형식
- `OpenAISelection`: `provider: "openai"`, `model`, 선택적 `api_key`, `reasoning_effort`
- `AnthropicSelection`: `provider: "anthropic"`, `model`, 선택적 `api_key`, `effort`
- `LLMResponse`: 답변 본문과 입력·출력 토큰 수. 사용량을 알 수 없으면 토큰 수는 `None`

`GET api_prefix/llm/providers`는 각 제공자의 `provider`, `label`, `configured`와 최상위 `default_provider`, `configuration_error`를 반환합니다. `configured`는 서버에 키가 등록되어 있는지만 나타내며 유효한 키인지 검사하지 않습니다. 등록 키가 없으면 `default_provider`는 `null`입니다. 기존 `LLM_API_KEY`의 제공자를 판별하지 못해도 UI를 열 수 있으며 `configuration_error`의 안내에 따라 제공자를 선택하고 키를 입력합니다.

`POST api_prefix/llm/models`는 `{"provider": "anthropic"}` 또는 `{"provider": "openai"}`를 받아 등록 키로 모델 목록을 조회합니다. UI나 직접 호출에서 입력한 키를 사용하려면 같은 요청 본문에 선택적 `api_key`를 전달합니다. 응답은 `provider`와 `models`이며 각 모델은 `provider`, `id`, `label` 및 OpenAI의 `reasoning_efforts` 또는 Claude의 `efforts`를 포함합니다. 키는 응답하지 않습니다.

OpenAI는 [app/services/openai_provider.py](app/services/openai_provider.py)가 Responses API를 사용합니다. [OpenAI 모델 조회 API](https://developers.openai.com/api/reference/resources/models/methods/list)는 모델별 추론 수준과 Responses 지원 여부를 제공하지 않으므로, API에서 조회한 모델 중 `gpt-`·`o숫자`·`chatgpt`로 시작하는 채팅 모델만 선택지로 보여 주고 임베딩·TTS·이미지 모델은 제외합니다. 조회한 모델에는 공통 추론 수준(`minimal`, `low`, `medium`, `high`)을 제안하며, 기본인 자동은 수준을 생략합니다. 지원하지 않는 모델에 추론 수준을 명시하면 해당 오류를 그대로 알립니다.

Claude는 [app/services/anthropic_provider.py](app/services/anthropic_provider.py)가 Messages API를 사용합니다. [Claude 모델 조회 API](https://platform.claude.com/docs/en/api/models/list)에서 활성 모델과 `capabilities.effort`의 지원 여부를 읽으며, 모델별로 지원하는 추론 수준만 보여 줍니다. Sonnet을 우선하고 같은 계열 안에서는 API가 반환한 최신순을 유지합니다. 모델 목록을 가져오지 못하거나 사용 가능한 모델이 없으면 고정된 대체 모델로 숨기지 않고 `502` 오류로 알립니다.

질문별 선택 예시는 다음과 같습니다. 아래 예시와 [question.json](examples/question.json)은 등록 키를 사용하므로 `api_key`를 포함하지 않습니다. `model`에는 자신의 키로 조회한 모델 ID를 사용합니다.

```json
{
  "question": "통신 설정에 필요한 파라미터를 알려줘.",
  "llm": {
    "provider": "anthropic",
    "model": "claude-sonnet-5-5",
    "effort": "low"
  }
}
```

OpenAI를 선택할 때는 `llm`을 다음처럼 전달합니다.

```json
{
  "provider": "openai",
  "model": "gpt-6.2-sol",
  "reasoning_effort": "medium"
}
```

추론 수준을 생략하거나 `null`로 전달하면 제공자의 요청에서 해당 파라미터를 생략해 모델 기본값을 사용합니다. OpenAI의 명시적 선택은 `reasoning.effort`, Claude의 명시적 선택은 `output_config.effort`에 전달합니다. 질문마다 모델 목록을 다시 확인하고 Pydantic에서 모델 접근 권한과 해당 모델의 추론 수준을 검증하므로 잘못된 모델·추론 수준은 `422`를 반환합니다. 검증 오류 응답에서도 API 키가 포함된 입력 원문을 제외합니다.

JSON에는 `openai_api_base_url`, `anthropic_api_base_url`, `gemini_api_base_url`, `nvidia_api_base_url`, `llm_timeout`을 관리합니다. Anthropic SDK가 `/v1/messages`와 `/v1/messages/count_tokens`를 붙이므로 `anthropic_api_base_url`에는 `/v1`을 넣지 않습니다. 주소는 SDK의 별도 환경변수에서 대체하지 않으며 `llm_timeout`은 모든 제공자에 공통 적용합니다.

Gemini는 [app/services/gemini_provider.py](app/services/gemini_provider.py)가 REST API를 직접 호출합니다. 모델 조회는 [모델 목록 API](https://ai.google.dev/api/models#method-models-list)의 결과 중 `generateContent`를 지원하는 모델만 골라 `displayName`을 표시하고, 생성은 `generateContent`로 답변을 만듭니다. JSON 응답 형식은 `responseMimeType`과 지시문으로 처리하고, 토큰 계산은 같은 입력의 `countTokens`를 사용합니다. 키는 URL이 아닌 `x-goog-api-key` 헤더로 전달합니다. 제공자가 추론 수준 선택지를 주지 않으므로 추론 수준 선택은 비활성화됩니다.

NVIDIA NIM은 [app/services/nvidia_provider.py](app/services/nvidia_provider.py)가 OpenAI 호환 chat completions를 사용합니다. 모델 목록과 생성은 NIM의 OpenAI 호환 엔드포인트를 그대로 사용하고, JSON 응답 형식은 지원이 모델마다 다르므로 지시문과 검증으로 처리합니다. NIM에는 토큰 계산 API가 없어 생성과 같은 최종 메시지를 토크나이저로 근사하며, 이 값은 근사치이므로 근거 예산이 실제와 소폭 다를 수 있습니다. 제공자가 추론 수준 선택지를 주지 않으므로 추론 수준 선택은 비활성화됩니다.

Claude의 `system` 메시지는 최상위 `system` 지시로 모으고, `user`·`assistant` 대화는 순서를 유지합니다. 공통 `response_format="json"`에는 별도 JSON 스키마가 없으므로 JSON 객체만 반환하도록 지시하고 Pydantic으로 응답을 검증합니다. [Claude 구조화 출력](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)의 스키마 강제 방식과는 다르며, 유효하지 않은 JSON은 `502` 오류로 알립니다. JSON 지시와 선택한 추론 수준은 토큰 계산에도 동일하게 전달합니다. [Anthropic 토큰 계산 API](https://platform.claude.com/docs/en/api/messages/count_tokens)는 `output_config.effort`를 지원하며, 계산 결과는 추정치이므로 실제 생성 사용량과 소폭 다를 수 있습니다.

Claude는 `end_turn`으로 완료된 응답의 텍스트 블록과 토큰 사용량을 공통 응답으로 반환합니다. 출력 한도 도달·거절 등 다른 종료 상태와 API 실패는 `502`, 키 누락은 `503`으로 전달합니다. 입력 토큰 계산 실패는 안내 메시지에서 원래 Claude HTTP 상태와 인증·권한·요청 제한을 구분하며, 시간 초과와 연결 실패도 별도로 알립니다. API 응답 원문·키·질문 본문은 오류 메시지에 포함하지 않습니다. 다른 제공자를 추가할 때는 `app/schemas.py`에 전용 선택·모델 옵션을 정의하고 `app/services/llm.py`에서 모델 조회·생성·토큰 계산을 연결합니다.

## 로컬 모델 파일

[BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3)와 [BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3)의 Python 추론용 파일을 받아 두었습니다. 두 모델은 총 20개 파일, 약 4.59 GB이며 중복 ONNX 파일과 설명용 이미지는 제외했습니다. `models/`는 `.gitignore`에 포함되어 있습니다.

모델 경로는 JSON의 `embedding_model`, `reranker_model`, `models_directory`에서 관리합니다. 상대 경로는 실행 위치와 관계없이 프로젝트 루트를 기준으로 해석합니다. 다운로드 revision은 `model_revisions`에 고정합니다.

다시 다운로드하려면 다음 명령을 실행합니다.

```cmd
python -m pip install -r requirements-model-download.txt
python -m scripts.download_models
```

추론은 [app/services/search_models.py](app/services/search_models.py)에 연결되어 있습니다. 임베딩은 CLS 토큰을 L2 정규화하고 재정렬 점수는 sigmoid로 정규화합니다. 모델과 토크나이저는 로컬 파일만 읽으며 원격 코드는 실행하지 않습니다.

현재 `model_device`는 `cpu`, 두 모델의 최대 입력 길이는 각각 512토큰, 재정렬 배치 크기는 2입니다. 처음 색인 복구·등록·검색에 모델이 필요할 때 읽는 시간이 추가되며 이후 요청에서 재사용합니다. `model_warmup_on_start`가 켜져 있으면 서버 시작 직후 등록 문서 수를 확인하고, 문서가 있을 때 백그라운드 스레드가 두 모델을 미리 읽어 첫 질문의 로딩 지연과 메모리 부족 실패를 줄입니다. 읽기에 실패하면 일정 간격으로 재시도하고 콘솔에 진행을 남기며, 등록 문서가 없거나 저장소를 확인하지 못하면 건너뜁니다. PostgreSQL 등록 문서가 없는 점검에서는 모델을 읽지 않습니다. 추론 의존성은 `requirements-inference.txt`에서 관리합니다.

## 파일 구조

```text
AGENTS.md
config/settings.json    # 비밀값이 아닌 실행 설정
compose.yaml            # JSON 설정을 전달받는 PostgreSQL 구성
app/
  main.py               # FastAPI 구성과 UI 빌드 결과 서빙
  core/config.py        # JSON 검증과 비밀 설정 로딩
  core/runtime.py       # 전용 WSL·Docker 실행과 Compose 환경 전달
  api/routes.py
  schemas.py
  services/
    llm.py
    anthropic_provider.py
    gemini_provider.py
    nvidia_provider.py
    openai_provider.py
    manuals.py
    manual_metadata.py
    equipment.py
    keyword_search.py
    query_expansion.py
    conversations.py
    context.py
    versions.py
    indexing.py
    markdown.py
    rag.py
    search_models.py
    model_warmup.py
ui-next/                # React UI 소스(Next.js), node_modules·.next·out은 Git 제외
examples/
  manual.md
  question.json
models/
data/manuals/           # UUID별 원본 Markdown과 변환 JSONL, Git 제외
config/query_terms.json   # 질의 용어 사전 (사용자 표현 → 매뉴얼 용어)
migrations/
  001_manuals.sql
  002_file_only_manuals.sql
  003_conversations.sql
  004_index_state.sql
scripts/
  run_server.py         # 설정에 따른 통합 서버 실행
  start_api.bat         # JSON의 Python으로 실행
  install_runtime.py    # 공식 이미지 검증과 전용 WSL·Docker 설치
  initialize_postgres.py
  initialize_manuals.py
  check_databases.py
  download_models.py
  import_documents.py   # 폴더 문서 일괄 변환·등록
  export_office_documents.py
  migrate_runtime.py    # Docker Desktop 볼륨 → 전용 런타임 이전
tests/
  test_anthropic_provider.py
  test_gemini_provider.py
  test_nvidia_provider.py
  test_config.py
  test_runtime.py
  test_install_runtime.py
  test_migrate_runtime.py
  test_conversations.py
  test_conversation_http.py
  test_context.py
  test_versions.py
  test_indexing.py
  test_equipment.py
  test_keyword_search.py
  test_query_expansion.py
  test_llm.py
  test_llm_http.py
  test_manual_metadata.py
  test_manuals.py
  test_manuals_http.py
  test_markdown.py
  test_document_conversion.py
  test_import_documents.py
  test_bulk_manuals.py
  test_openai_provider.py
  test_rag.py
  test_search_models.py
  test_model_warmup.py
.env                    # 비밀값, Git 제외
requirements.txt
requirements-dev.txt
requirements-inference.txt
requirements-model-download.txt
```

라우터 분리는 [FastAPI 공식 문서](https://fastapi.tiangolo.com/tutorial/bigger-applications/)를 참고할 수 있습니다.

## 코드 검증

설정 테스트는 임시 JSON과 가짜 키를 사용합니다. 런타임 설치 테스트는 모의 다운로드·WSL 명령으로 체크섬 불일치 거부, 기존 배포판과 설치 폴더 보존, 해당 배포판에 한정한 기동을 검증합니다. 런타임 테스트는 저장소 준비 순서, UI 빌드 결과가 없을 때의 기동 중단과 비밀값의 환경 전달을 확인합니다. 제공자 테스트는 모델 조회·지원 옵션·요청 구성·오류 처리를, LLM HTTP 테스트는 질문별 선택·자동 선택·잘못된 모델과 옵션·키 비노출을 검증합니다. 대화 테스트는 세션 격리·후속 질문 보완·본문 세션 식별자 우선과 목록·조회·삭제의 보관 규칙·404 처리를 확인합니다. 명시된 문서 메타데이터의 추출·미확인 처리, Markdown 분할과 임시 파일의 MD·JSONL 보관도 확인합니다. 장비 식별 테스트는 메모리 Qdrant로 등록 이름의 경계 일치, 목록의 페이지 조회, 게시 세대 카탈로그 수집과 메타데이터 필터의 미확인 문서 보존을 확인합니다. 모델·DB·AI는 모의 객체로 대체해 파일만 받는 등록, 실패 처리, 자동 검색의 한도·출처와 일반 답변 분기를 검증합니다. React UI의 연결·질문 흐름은 빌드와 수동 확인으로 검증합니다. 테스트는 실제 유료 AI API를 호출하지 않으며, 실제 문서에 대한 답변 품질 검증은 별도로 필요합니다.

정적 검사는 [ruff](https://docs.astral.sh/ruff/)로 수행하며 규칙은 `pyproject.toml`의 `[tool.ruff]`에서 관리합니다.

```cmd
python -m ruff check .
python -m unittest discover -s tests -v
```

## 다음 작업 순서

1. 실제 매뉴얼 한 개를 Markdown으로 정리해 업로드하고, 보관된 원본·JSONL과 분할된 표·줄 출처를 확인합니다.
2. 채팅 UI에서 제공자를 선택하고 API 키를 연결한 뒤 모델·추론 수준을 선택해 실제 매뉴얼 질문으로 답변·출처·근거 부족 처리를 확인합니다. 등록 키를 사용하려면 환경변수나 `.env`에 `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `NVIDIA_API_KEY` 중 쓸 제공자의 키를 설정할 수 있습니다. 실제 유료 AI API 호출부터 사용료가 발생합니다.
3. 한국어 질문과 영어·중국어 원문으로 검색 정확도, 추가 검색 효과, 응답 시간과 사용량을 평가한 뒤 JSON 한도를 조정합니다.
4. 실제 문서에서 파라미터·오류 코드 검색과 후속 질문의 맥락 유지가 적절한지 확인합니다.
# RAG_forAXBIS
