"use client"

/**
 * ChatInput
 * - 질문 입력 폼만 담당
 * - LLM이 연결되지 않았으면 입력을 막는다 (설정 모달에서 연결)
 */
import { useState, type FormEvent } from "react"
import { Send } from "lucide-react"

interface ChatInputProps {
  connected: boolean
  loading: boolean
  onSubmit: (question: string) => void
}

export default function ChatInput({ connected, loading, onSubmit }: ChatInputProps) {
  const [input, setInput] = useState("")

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    const question = input.trim()
    if (!question || loading) return
    if (!connected) return
    setInput("")
    onSubmit(question)
  }

  return (
    <div className="border-t border-[#2e2e2e] p-4">
      <form onSubmit={handleSubmit} className="flex gap-2 items-center">
        {/* 질문 입력 */}
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={
            connected
              ? "매뉴얼 관련 질문을 입력하세요..."
              : "설정에서 AI를 연결한 뒤 질문할 수 있습니다"
          }
          disabled={!connected || loading}
          className="flex-1 bg-[#191919] border border-[#2e2e2e] rounded-xl px-4 py-3 text-sm text-white placeholder:text-[#555] focus:ring-2 focus:ring-white/20 focus:border-white/40 outline-none transition-all disabled:opacity-50"
        />

        {/* 전송 버튼 */}
        <button
          type="submit"
          disabled={!connected || loading || !input.trim()}
          className="bg-white text-black px-4 py-3 rounded-xl hover:bg-white/90 transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  )
}
