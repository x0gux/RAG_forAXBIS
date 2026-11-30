/**
 * A 서버(FastAPI) API 계약 타입
 * - app/schemas.py의 요청·응답 모델과 1:1로 대응한다
 */

/** 질문·답변의 근거 정보 */
export interface ManualMetadata {
  manufacturers: string[]
  robot_models: string[]
  manual_versions: string[]
}

/** 답변 근거 청크 (app/schemas.py의 Source) */
export interface Source {
  manual_id: string
  chunk_id: string
  chunk_index?: number | null
  title: string
  page_number?: number | null
  section_path: string[]
  line_start?: number | null
  line_end?: number | null
  content: string
  metadata: ManualMetadata
}

/** 채팅 화면의 한 메시지 */
export interface ChatMessage {
  role: string
  content: string
  /** 매뉴얼 근거 목록 (assistant 메시지에만 존재) */
  sources?: Source[]
  /** manual: 매뉴얼 근거 답변, general: 등록 문서가 없어 일반 지식으로 생성 */
  answerMode?: "manual" | "general"
}

/** 사이드바의 UI 세션 (localStorage 보관) */
export interface Session {
  id: string
  title: string
  groupId: string | null
  messages: ChatMessage[]
  /** 생성 시각 (ISO 8601). 이전 버전 데이터에는 없을 수 있음 */
  createdAt?: string
  /** 이 세션이 이어가는 서버 대화 세션 식별자. 첫 질문 전에는 비어 있음 */
  serverSessionId?: string | null
}

/** 사이드바의 세션 묶음 (localStorage 보관) */
export interface Group {
  id: string
  name: string
}

// ===== LLM 제공자·모델 계약 =====

export type Provider = "openai" | "anthropic" | "gemini" | "nvidia"

/** 제공자 한 줄 (GET /llm/providers) */
export interface LLMProviderOption {
  provider: Provider
  label: string
  /** 서버에 등록된 키가 있는지 (응답에 키 값은 없음) */
  configured: boolean
}

export interface LLMProvidersResponse {
  providers: LLMProviderOption[]
  default_provider: Provider | null
  /** 서버 측 설정 오류 안내 문구 */
  configuration_error: string | null
}

export interface OpenAIModelOption {
  provider: "openai"
  id: string
  label: string
  reasoning_efforts: string[]
}

export interface AnthropicModelOption {
  provider: "anthropic"
  id: string
  label: string
  efforts: string[]
}

/** Gemini·NVIDIA는 제공자가 추론 수준 선택지를 주지 않아 efforts가 비어 있다 */
export interface SimpleModelOption {
  provider: "gemini" | "nvidia"
  id: string
  label: string
  efforts: string[]
}

export type LLMModelOption = OpenAIModelOption | AnthropicModelOption | SimpleModelOption

export interface LLMModelsResponse {
  provider: Provider
  models: LLMModelOption[]
}

/** POST /questions의 llm 필드 (제공자별 추론 수준 필드가 다름) */
export interface OpenAISelection {
  provider: "openai"
  model: string
  api_key?: string
  reasoning_effort?: string
}

export interface AnthropicSelection {
  provider: "anthropic"
  model: string
  api_key?: string
  effort?: string
}

/** Gemini·NVIDIA는 추론 수준 옵션이 없다 */
export interface SimpleSelection {
  provider: "gemini" | "nvidia"
  model: string
  api_key?: string
}

export type LLMSelection = OpenAISelection | AnthropicSelection | SimpleSelection

/** POST /questions 응답 */
export interface QuestionResponse {
  answer: string
  answer_mode: "manual" | "general"
  sources: Source[]
  /** 답변이 저장된 대화 세션 식별자 (질문 API는 항상 채워 반환) */
  session_id?: string | null
}

/** POST /manuals 응답 (매뉴얼 등록 완료) */
export interface ManualCreateResponse {
  manual_id: string
  page_count: number
  chunk_count: number
  source_path: string
  jsonl_path: string
  metadata: ManualMetadata
}

/** 등록되어 검색 대상에 포함된 매뉴얼 (GET /manuals/documents) */
export interface ManualSummary {
  manual_id: string
  title: string
  source_filename: string
  created_at: string
}

export interface ManualListResponse {
  manuals: ManualSummary[]
}

/** 데이터 폴더의 Markdown 파일 (GET /manuals/sources) */
export interface ManualSource {
  filename: string
  size_bytes: number
  registered: boolean
}

export interface ManualSourceListResponse {
  sources: ManualSource[]
}

/** 서버에 저장된 대화 한 턴 (GET /conversations/{id}) */
export interface ConversationTurn {
  question: string
  resolved_question: string
  answer: string
  source_metadata: ManualMetadata[]
}

/** GET /conversations/{id} 응답 */
export interface ConversationDetailResponse {
  session_id: string
  title: string
  turns: ConversationTurn[]
}
