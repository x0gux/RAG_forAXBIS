"use client"

import { useEffect, useState } from "react"
import Sidebar from "@/components/sidebar"
import Chat from "@/components/chat"
import SettingsModal from "@/components/SettingsModal"
import {
  createConversation,
  deleteConversation,
  fetchConversation,
  fetchManualSources,
  fetchManuals,
  getApiErrorMessage,
  importManualSource,
  sendQuestion,
  uploadManual,
} from "@/services/api"
import { useLlmConnection } from "@/hooks/useLlmConnection"
import { useSessionManagement } from "@/hooks/useSessionManagement"
import type { ChatMessage, ManualSource, ManualSummary } from "@/types"

/**
 * Home 페이지
 * - 훅(useSessionManagement, useLlmConnection)에 상태/로직을 위임한다
 * - 이벤트 핸들러 정의와 컴포넌트 조립(와이어링)만 담당한다
 * - A 서버 계약: 질문은 POST /questions, 세션 관리는 POST·GET·DELETE /conversations
 */
export default function Home() {
  // ===== 세션/그룹 관리 (UI 세션은 localStorage 보관) =====
  const {
    sessions,
    groups,
    activeSessionId,
    setActiveSessionId,
    activeSession,
    updateSession,
    newSession,
    deleteSession,
    createGroup,
    deleteGroup,
    moveSession,
  } = useSessionManagement()

  // ===== LLM 연결 (제공자 조회 → 키 입력 → 모델 조회 → 선택) =====
  const llm = useLlmConnection()

  // ===== UI 상태 =====
  const [settingsOpen, setSettingsOpen] = useState(false)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [chatLoading, setChatLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [importing, setImporting] = useState<string | null>(null)
  const [registeredManuals, setRegisteredManuals] = useState<ManualSummary[]>([])
  const [manualSources, setManualSources] = useState<ManualSource[]>([])

  /** 설정 모달을 열 때 등록 현황과 데이터 폴더 파일을 다시 읽는다 */
  useEffect(() => {
    if (!settingsOpen) return
    fetchManuals().then(setRegisteredManuals).catch(() => setRegisteredManuals([]))
    fetchManualSources().then(setManualSources).catch(() => setManualSources([]))
  }, [settingsOpen])

  /** 등록 결과 뒤에 목록을 새로 읽어 등록됨 표시를 맞춘다 */
  const refreshManualData = () => {
    fetchManuals().then(setRegisteredManuals).catch(() => { })
    fetchManualSources().then(setManualSources).catch(() => { })
  }

  /** 질문 전송: 세션에 묶인 서버 대화로 POST /questions 호출 */
  const handleAsk = async (question: string) => {
    const selection = llm.buildSelection()
    if (!selection) {
      // 연결 전이면 설정 모달로 안내한다
      setSettingsOpen(true)
      return
    }

    // 활성 세션이 없으면 새로 생성 (제목 = 질문)
    let sid = activeSessionId
    if (!sessions.find((s) => s.id === sid)) {
      sid = newSession().id
    }

    // 쿠키에 묶인 다른 대화를 이어가지 않도록 세션마다 서버 세션 식별자를 확보한다
    let serverSessionId =
      sessions.find((s) => s.id === sid)?.serverSessionId ?? null
    if (!serverSessionId) {
      try {
        serverSessionId = await createConversation()
      } catch (err) {
        const errMsg: ChatMessage = {
          role: "assistant",
          content: `오류: ${getApiErrorMessage(err, "대화 세션을 만들지 못했습니다.")}`,
        }
        updateSession(sid, (s) => ({ ...s, messages: [...s.messages, errMsg] }))
        return
      }
      updateSession(sid, (s) => ({ ...s, serverSessionId }))
    }

    const userMsg: ChatMessage = { role: "user", content: question }
    updateSession(sid, (s) => ({ ...s, messages: [...s.messages, userMsg] }))
    setChatLoading(true)

    try {
      const res = await sendQuestion({
        question,
        llm: selection,
        session_id: serverSessionId,
      })
      if (res.session_id && res.session_id !== serverSessionId) {
        // 만료 등으로 서버가 새 식별자를 발급했으면 다시 묶는다
        updateSession(sid, (s) => ({ ...s, serverSessionId: res.session_id }))
      }
      const assistantMsg: ChatMessage = {
        role: "assistant",
        content: res.answer,
        sources: res.sources,
        answerMode: res.answer_mode,
      }
      updateSession(sid, (s) => ({
        ...s,
        title: s.title === "새로운 세션" ? question.slice(0, 24) : s.title,
        messages: [...s.messages, assistantMsg],
      }))
    } catch (err) {
      const errMsg: ChatMessage = {
        role: "assistant",
        content: `오류: ${getApiErrorMessage(err, "질문 처리에 실패했습니다.")}`,
      }
      updateSession(sid, (s) => ({ ...s, messages: [...s.messages, errMsg] }))
    } finally {
      setChatLoading(false)
    }
  }

  /** 세션 삭제: 서버 대화 이력도 함께 지우고 UI 목록에서 제거한다 */
  const removeSession = (id: string) => {
    const target = sessions.find((s) => s.id === id)
    if (target?.serverSessionId) {
      deleteConversation(target.serverSessionId).catch(() => { })
    }
    deleteSession(id)
  }

  // 전환한 세션에 로컬 메시지가 없으면 서버 이력으로 복원한다 (출처 목록은 서버에 없음)
  useEffect(() => {
    const session = sessions.find((s) => s.id === activeSessionId)
    const serverId = session?.serverSessionId
    if (!serverId || (session && session.messages.length > 0)) return
    let cancelled = false
    fetchConversation(serverId)
      .then((detail) => {
        if (cancelled) return
        const messages = detail.turns.flatMap((turn) => [
          { role: "user", content: turn.question },
          { role: "assistant", content: turn.answer },
        ])
        updateSession(session.id, (s) =>
          s.messages.length === 0 ? { ...s, messages } : s
        )
      })
      .catch(() => { })
    return () => {
      cancelled = true
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeSessionId])

  /** 매뉴얼 등록: .md 파일 한 개를 POST /manuals로 업로드한다 */
  const handleManualUpload = async (file: File) => {
    setUploading(true)
    try {
      const res = await uploadManual(file)
      refreshManualData()
      alert(`등록 완료: ${res.chunk_count}개 청크 · ${res.page_count}페이지`)
    } catch (err) {
      alert(`등록 실패: ${getApiErrorMessage(err, "매뉴얼 등록에 실패했습니다.")}`)
    } finally {
      setUploading(false)
    }
  }

  /** 데이터 폴더 파일 등록: 업로드 없이 서버에 있는 파일로 등록한다 */
  const handleManualSourceImport = async (filename: string) => {
    setImporting(filename)
    try {
      const res = await importManualSource(filename)
      refreshManualData()
      alert(`등록 완료: ${res.chunk_count}개 청크 · ${res.page_count}페이지`)
    } catch (err) {
      alert(`등록 실패: ${getApiErrorMessage(err, "매뉴얼 등록에 실패했습니다.")}`)
    } finally {
      setImporting(null)
    }
  }

  // ===== 렌더링 =====
  return (
    <div className="flex h-screen bg-[#121212]">
      {/* 사이드바: 너비 애니메이션으로 좌우 슬라이드 열림/닫힘 */}
      <div
        className={`h-screen shrink-0 overflow-hidden transition-[width] duration-300 ease-in-out ${
          sidebarOpen ? "w-[350px]" : "w-0"
        }`}
      >
        <Sidebar
          groups={groups}
          sessions={sessions}
          activeSessionId={activeSessionId}
          onSelectSession={setActiveSessionId}
          onNewSession={newSession}
          onCreateGroup={createGroup}
          onMoveSession={moveSession}
          onDeleteSession={removeSession}
          onDeleteGroup={deleteGroup}
          onOpenSettings={() => setSettingsOpen(true)}
          onToggleSidebar={() => setSidebarOpen(false)}
        />
      </div>

      <div className="flex-1 flex flex-col overflow-hidden relative">
        {/* 사이드바가 닫혀 있을 때만 표시되는 재개 버튼 */}
        {!sidebarOpen && (
          <button
            onClick={() => setSidebarOpen(true)}
            title="사이드바 열기"
            className="absolute top-[25px] left-[20px] z-10 size-[17px] opacity-80 hover:opacity-100 transition-opacity cursor-pointer"
          >
            <img
              src="/icons/layout-left.svg"
              alt="사이드바 열기"
              className="size-full -scale-x-100"
            />
          </button>
        )}
        <Chat
          messages={activeSession?.messages || []}
          loading={chatLoading}
          connected={llm.connected}
          notice={llm.connectionError}
          onOpenSettings={() => setSettingsOpen(true)}
          onSubmit={handleAsk}
        />
      </div>

      <SettingsModal
        isOpen={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        llm={llm}
        uploading={uploading}
        importing={importing}
        registeredManuals={registeredManuals}
        manualSources={manualSources}
        onManualUpload={handleManualUpload}
        onManualSourceImport={handleManualSourceImport}
      />
    </div>
  )
}
