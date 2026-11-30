/**
 * A 서버(FastAPI) API 클라이언트
 * - 모든 백엔드 호출을 담당하며 페이지 컴포넌트는 엔드포인트를 몰라도 된다
 * - 기본값은 상대경로 → next.config.js의 rewrite 프록시가 A 서버로 전달
 * - 정적 export로 FastAPI에 직접 서빙하는 배포(Phase 3)에서도 같은 상대경로가 동작한다
 */

import axios from "axios"
import type {
  ConversationDetailResponse,
  LLMModelsResponse,
  LLMProvidersResponse,
  LLMSelection,
  ManualCreateResponse,
  Provider,
  QuestionResponse,
} from "@/types"

/**
 * API 접두 경로
 * - A 서버 config/settings.json의 api_prefix와 일치해야 한다
 * - 접두사를 변경했을 때만 NEXT_PUBLIC_API_PREFIX로 오버라이드
 */
const API_PREFIX = process.env.NEXT_PUBLIC_API_PREFIX || "/api/v1"

const api = axios.create({ baseURL: API_PREFIX })

/**
 * API 오류 응답에서 사용자 안내 문구를 뽑아낸다.
 * - A 서버는 detail을 {code, message} 객체로 반환하거나,
 *   Pydantic 검증 오류는 detail을 목록으로 반환한다
 */
export function getApiErrorMessage(error: unknown, fallback: string): string {
  if (!axios.isAxiosError(error)) {
    return error instanceof Error && error.message ? error.message : fallback
  }
  const detail = error.response?.data?.detail
  if (typeof detail === "string") return detail
  if (detail && typeof detail === "object" && "message" in detail) {
    return String(detail.message)
  }
  if (Array.isArray(detail) && detail.length > 0) {
    const first = detail[0]
    return first?.msg ? String(first.msg) : fallback
  }
  if (error.code === "ECONNABORTED") return "요청 시간이 초과되었습니다."
  return fallback
}

// ===== GET =====

/** 제공자 목록과 등록 키 유무 조회 (GET /llm/providers, 키 값은 반환하지 않음) */
export const fetchLlmProviders = async (): Promise<LLMProvidersResponse> => {
  const { data } = await api.get<LLMProvidersResponse>("/llm/providers")
  return data
}

// ===== POST =====

/**
 * 입력하거나 등록한 키로 모델 목록 조회 (POST /llm/models)
 * - 키는 이 요청에서만 사용되고 서버에 저장되지 않는다
 */
export const fetchLlmModels = async (credentials: {
  provider: Provider
  api_key?: string
}): Promise<LLMModelsResponse> => {
  const { data } = await api.post<LLMModelsResponse>("/llm/models", credentials)
  return data
}

/**
 * 질문 전송 (POST /questions)
 * - session_id를 보내면 쿠키와 무관하게 그 세션의 문맥으로 답한다
 * - 응답의 session_id는 답변이 저장된 세션이므로 UI 세션에 다시 묶는다
 */
export const sendQuestion = async (payload: {
  question: string
  llm: LLMSelection
  session_id?: string
}): Promise<QuestionResponse> => {
  const { data } = await api.post<QuestionResponse>("/questions", payload)
  return data
}

/**
 * 빈 대화 세션을 만들고 식별자를 반환한다 (POST /conversations)
 * - 쿠키에 묶인 기존 대화를 이어가지 않을 새 UI 세션의 첫 질문에 사용한다
 */
export const createConversation = async (): Promise<string> => {
  const { data } = await api.post<{ session_id: string }>("/conversations")
  return data.session_id
}

/** 세션 이력 조회 (GET /conversations/{id}) */
export const fetchConversation = async (
  sessionId: string
): Promise<ConversationDetailResponse> => {
  const { data } = await api.get<ConversationDetailResponse>(
    `/conversations/${sessionId}`
  )
  return data
}

/** 세션 삭제 (DELETE /conversations/{id}) */
export const deleteConversation = async (sessionId: string): Promise<void> => {
  await api.delete(`/conversations/${sessionId}`)
}

/**
 * Markdown 매뉴얼 등록 (POST /manuals, multipart 단일 .md 파일)
 * - 원문·JSONL·DB·벡터 색인 등록이 모두 끝나야 201을 반환한다
 */
export const uploadManual = async (file: File): Promise<ManualCreateResponse> => {
  const formData = new FormData()
  formData.append("file", file)
  const { data } = await api.post<ManualCreateResponse>("/manuals", formData)
  return data
}
