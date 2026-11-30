# ui-next — 매뉴얼 RAG React 프론트엔드

FastAPI가 직접 서빙하는 React(Next.js) UI입니다. `app/api/routes.py`의 계약에
맞춰 채팅·매뉴얼 등록·세션 관리를 한 화면에서 제공합니다.

## 빌드와 배포

서버(`scripts/start_api.bat` 또는 `python -m scripts.run_server`)는
`config/settings.json`의 `ui_export_directory`(현재 `ui-next/out`)의 빌드 결과를
서빙하므로, 처음 배포하거나 화면을 고친 뒤에는 빌드가 필요합니다.

```bash
cd ui-next
npm install
npm run build
```

빌드 결과가 없으면 run_server가 시작 전에 빌드를 안내하고 서버를 실행하지
않습니다. 빌드 결과(`out/`)는 Git에 포함되지 않습니다.

## 개발 서버

화면을 고치는 동안에는 A 서버를 실행한 상태에서 개발 서버로 바로 검증할 수
있습니다.

```bash
cd ui-next
npm install
npm run dev
```

브라우저에서 `http://localhost:3000` 접속.

- 백엔드 주소는 `BACKEND_INTERNAL_URL` 환경변수로 지정하며, A 서버
  `config/settings.json`의 `server_url`(기본 `http://127.0.0.1:8000`)과
  일치시킵니다. `next.config.js`가 개발 서버에서만 rewrite 프록시로
  `/api/v1/*`와 `/health`를 전달하므로 CORS 설정이 필요 없습니다.
- A 서버의 `api_prefix`를 변경했다면 `NEXT_PUBLIC_API_PREFIX`도 함께 지정합니다.

## A 서버와의 연결 방식

| 화면 동작 | API |
| --- | --- |
| 제공자 목록 조회 | `GET /api/v1/llm/providers` |
| 키로 모델 목록 조회 (설정 → AI 연결 탭) | `POST /api/v1/llm/models` |
| 질문·답변·근거 표시 | `POST /api/v1/questions` |
| 매뉴얼 등록 (설정 → 매뉴얼 등록 탭) | `POST /api/v1/manuals` |
| 새 세션의 첫 질문용 빈 세션 발급 | `POST /api/v1/conversations` |
| 세션 전환 시 이력 복원 | `GET /api/v1/conversations/{session_id}` |
| 세션 삭제 (사이드바 삭제와 동기화) | `DELETE /api/v1/conversations/{session_id}` |

- API 키는 브라우저 세션 상태에만 존재하며 저장하지 않습니다.
- 사이드바의 각 UI 세션은 서버 대화 세션 식별자(`serverSessionId`)와 묶여
  전환·삭제가 서버와 동기화됩니다. 질문 본문에 세션 식별자를 넣어 쿠키와
  무관하게 해당 대화의 문맥을 이어갑니다.
- 세션을 전환할 때 로컬 메시지가 없으면 서버 이력으로 복원합니다. 서버 이력에는
  답변 장비 메타데이터만 저장되므로 복원한 답변에는 근거 목록이 표시되지 않고,
  근거 목록은 해당 브라우저에서 답변을 받았을 때만 보관됩니다.
- 세션 묶음(그룹)은 이 브라우저(localStorage)의 UI 조직 도구입니다.

## 아직 지원하지 않는 것 (다음 단계 예정)

- 질문 시 장비(제조사·모델) 선택 — 서버의 `GET /api/v1/equipment` 카탈로그를
  검색 범위 선택 UI로 연결하는 것은 질문 요청에 장비 조건 필드가 추가된 후
  진행합니다.
