"use client"

/**
 * SessionRow
 * - 개별 세션 행 렌더링 + 호버 액션(그룹 이동/삭제)만 담당
 */
import { useState } from "react"
import { Trash2, FolderInput } from "lucide-react"
import type { Session, Group } from "@/types"
import { formatDate } from "./utils"

interface SessionRowProps {
  session: Session
  groups: Group[]
  activeSessionId: string
  /** 그룹 안에 속해 있는지 (들여쓰기/삭제 동작 결정) */
  grouped: boolean
  onSelectSession: (id: string) => void
  onMoveSession: (sessionId: string, groupId: string | null) => void
  onDeleteSession: (id: string) => void
}

export default function SessionRow({
  session,
  groups,
  activeSessionId,
  grouped,
  onSelectSession,
  onMoveSession,
  onDeleteSession,
}: SessionRowProps) {
  const [moveMenuOpen, setMoveMenuOpen] = useState(false)

  return (
    <li className="relative">
      <div
        onClick={() => onSelectSession(session.id)}
        className={`group w-full min-h-[44px] flex items-center rounded-[12px] px-[16px] py-1 cursor-pointer transition-colors ${
          session.id === activeSessionId
            ? "bg-[#191919]"
            : "hover:bg-[#191919]/70"
        } ${grouped ? "pl-[30px]" : ""}`}
      >
        <div className="flex-1 min-w-0 flex flex-col justify-center gap-[1px]">
          <span
            className={`truncate text-sm leading-tight ${
              session.id === activeSessionId ? "text-white" : "text-[#ababab]"
            }`}
          >
            {session.title}
          </span>
          {session.createdAt && (
            <span className="text-[10px] leading-none text-[#555]">
              {formatDate(session.createdAt)}
            </span>
          )}
        </div>

        {/* 호버 시: 그룹 이동 / 삭제(또는 그룹에서 제거) 버튼 */}
        <div
          className={`hidden group-hover:flex items-center gap-1 ${
            moveMenuOpen ? "!flex" : ""
          }`}
        >
          <button
            title="그룹으로 이동"
            onClick={(e) => {
              e.stopPropagation()
              setMoveMenuOpen((v) => !v)
            }}
            className="p-1 rounded hover:bg-white/10 text-[#ababab] hover:text-white cursor-pointer"
          >
            <FolderInput className="w-3.5 h-3.5" />
          </button>
          <button
            title={
              grouped
                ? "그룹에서 제거 (채팅 및 작업으로 이동)"
                : "세션 삭제"
            }
            onClick={(e) => {
              e.stopPropagation()
              if (grouped) {
                // 그룹 안의 세션 삭제 → 채팅 및 작업으로 이동
                onMoveSession(session.id, null)
              } else {
                onDeleteSession(session.id)
              }
            }}
            className="p-1 rounded hover:bg-white/10 text-[#ababab] hover:text-red-400 cursor-pointer"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* 그룹 이동 메뉴 */}
      {moveMenuOpen && (
        <>
          {/* 클릭 백드롭 */}
          <div
            className="fixed inset-0 z-20"
            onClick={() => setMoveMenuOpen(false)}
          />
          <div className="absolute right-3 top-[48px] z-30 w-44 bg-[#1f1f1f] border border-[#2e2e2e] rounded-xl shadow-2xl py-1 overflow-hidden">
            <p className="px-3 py-1.5 text-[11px] text-[#666]">그룹으로 이동</p>
            {groups.map((g) => (
              <button
                key={g.id}
                onClick={() => {
                  onMoveSession(session.id, g.id)
                  setMoveMenuOpen(false)
                }}
                className="w-full text-left px-3 py-2 text-sm text-[#ababab] hover:bg-white/10 hover:text-white transition-colors cursor-pointer"
              >
                {g.name}
                {session.groupId === g.id && (
                  <span className="text-[10px] text-[#555] ml-1">(현재)</span>
                )}
              </button>
            ))}
            {groups.length === 0 && (
              <p className="px-3 py-2 text-xs text-[#555]">생성된 그룹이 없습니다</p>
            )}
            {session.groupId !== null && (
              <>
                <div className="my-1 border-t border-[#2e2e2e]" />
                <button
                  onClick={() => {
                    onMoveSession(session.id, null)
                    setMoveMenuOpen(false)
                  }}
                  className="w-full text-left px-3 py-2 text-sm text-[#ababab] hover:bg-white/10 hover:text-white transition-colors cursor-pointer"
                >
                  그룹에서 제거
                </button>
              </>
            )}
          </div>
        </>
      )}
    </li>
  )
}
