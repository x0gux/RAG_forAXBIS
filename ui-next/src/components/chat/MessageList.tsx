"use client"

/**
 * MessageList
 * - 채팅 메시지 목록 렌더링만 담당 (로직 없음)
 * - answer_mode가 general인 답변에는 일반 지식 안내 문구를 붙인다
 */
import { useEffect, useRef } from "react"
import { Loader2 } from "lucide-react"
import ReactMarkdown from "react-markdown"
import type { ChatMessage } from "@/types"
import SourcesCollapsible from "./SourcesCollapsible"

interface MessageListProps {
  messages: ChatMessage[]
  loading: boolean
  notice: string | null
  onOpenSettings: () => void
}

/** 개별 메시지 버블 */
function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user"

  return (
    <div className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] p-3.5 rounded-2xl text-[15px] leading-relaxed ${
          isUser
            ? "bg-white/10 text-white"
            : "bg-[#191919] border border-[#2e2e2e] text-[#e5e5e5]"
        }`}
      >
        {isUser ? (
          message.content
        ) : (
          <>
            {message.answerMode === "general" && (
              <p className="text-[11px] text-[#777] mb-1.5">
                등록된 매뉴얼이 없어 일반 지식으로 생성한 답변입니다.
              </p>
            )}
            <div className="[&_strong]:text-white [&_li]:ml-4 [&_code]:bg-white/10 [&_code]:px-1 [&_code]:rounded">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>
            {message.sources && message.sources.length > 0 && (
              <SourcesCollapsible sources={message.sources} />
            )}
          </>
        )}
      </div>
    </div>
  )
}

/** 빈 상태 (메시지 없을 때) */
function EmptyState({
  notice,
  onOpenSettings,
}: {
  notice: string | null
  onOpenSettings: () => void
}) {
  return (
    <div className="h-full flex flex-col items-center justify-center text-center">
      <img src="/icons/logo-axia.svg" alt="Axia" className="h-10 w-auto opacity-90 mb-4" />
      {notice ? (
        <>
          <p className="text-[#ababab] text-sm max-w-[320px]">{notice}</p>
          <button
            onClick={onOpenSettings}
            className="mt-4 px-4 py-2 text-sm rounded-xl bg-white/10 text-white hover:bg-white/20 transition-colors cursor-pointer"
          >
            설정 열기
          </button>
        </>
      ) : (
        <p className="text-[#ababab] text-sm">매뉴얼 관련 질문을 입력하세요</p>
      )}
    </div>
  )
}

/** 로딩 인디케이터 */
function LoadingIndicator() {
  return (
    <div className="flex justify-start items-center gap-2">
      <div className="p-3.5 bg-[#191919] border border-[#2e2e2e] rounded-2xl flex items-center gap-2">
        <Loader2 className="w-4 h-4 animate-spin text-[#ababab]" />
        <span className="text-sm font-medium text-[#ababab]">
          매뉴얼을 검색하고 답변을 생성하고 있습니다...
        </span>
      </div>
    </div>
  )
}

export default function MessageList({
  messages,
  loading,
  notice,
  onOpenSettings,
}: MessageListProps) {
  const endRef = useRef<HTMLDivElement>(null)

  // 새 메시지가 추가되면 맨 아래로 스크롤
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages, loading])

  return (
    <div className="flex-1 overflow-y-auto no-scrollbar p-6 space-y-4">
      {messages.length === 0 && !loading && (
        <EmptyState notice={notice} onOpenSettings={onOpenSettings} />
      )}

      {messages.map((msg, i) => (
        <MessageBubble key={i} message={msg} />
      ))}

      {loading && <LoadingIndicator />}

      <div ref={endRef} />
    </div>
  )
}
