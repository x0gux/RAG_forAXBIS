"use client"

/**
 * Chat (조립 컴포넌트)
 * - 하위 컴포넌트들을 와이어링하는 것만 담당
 * - MessageList → 메시지 렌더링, ChatInput → 질문 입력
 * - LLM 연결 전에는 입력을 막고 안내를 표시한다
 */
import MessageList from "./MessageList"
import ChatInput from "./ChatInput"
import type { ChatMessage } from "@/types"

interface ChatProps {
  messages: ChatMessage[]
  loading: boolean
  /** LLM 연결이 완료되어 질문할 수 있는지 */
  connected: boolean
  /** 서버 연결 실패 등 상단 안내 문구 */
  notice: string | null
  onOpenSettings: () => void
  onSubmit: (question: string) => void
}

export default function Chat({
  messages,
  loading,
  connected,
  notice,
  onOpenSettings,
  onSubmit,
}: ChatProps) {
  return (
    <div className="flex-1 flex flex-col overflow-hidden bg-[#121212]">
      {/* 메시지 목록 */}
      <MessageList
        messages={messages}
        loading={loading}
        notice={notice}
        onOpenSettings={onOpenSettings}
      />

      {/* 입력 영역 */}
      <ChatInput connected={connected} loading={loading} onSubmit={onSubmit} />
    </div>
  )
}
