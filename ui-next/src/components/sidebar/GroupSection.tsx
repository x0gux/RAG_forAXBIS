"use client"

/**
 * GroupSection
 * - 그룹 목록 섹션만 담당 (그룹 생성 폼 + 그룹별 세션 렌더링)
 */
import { useState } from "react"
import { Plus, Trash2 } from "lucide-react"
import type { Session, Group } from "@/types"
import SessionRow from "./SessionRow"
import { makeByDate, matchesQuery, type SortOrder } from "./utils"

interface GroupSectionProps {
  groups: Group[]
  sessions: Session[]
  activeSessionId: string
  searchQuery: string
  onSelectSession: (id: string) => void
  onCreateGroup: (name: string) => void
  onMoveSession: (sessionId: string, groupId: string | null) => void
  onDeleteSession: (id: string) => void
  /** 그룹 삭제: 소속 세션은 채팅 및 작업으로 이동 */
  onDeleteGroup: (id: string) => void
}

export default function GroupSection({
  groups,
  sessions,
  activeSessionId,
  searchQuery,
  onSelectSession,
  onCreateGroup,
  onMoveSession,
  onDeleteSession,
  onDeleteGroup,
}: GroupSectionProps) {
  const [formOpen, setFormOpen] = useState(false)
  const [groupName, setGroupName] = useState("")
  const [sort, setSort] = useState<SortOrder>("newest")

  const toggleSort = () =>
    setSort((o) => (o === "newest" ? "oldest" : "newest"))

  const submitGroup = () => {
    const name = groupName.trim()
    if (!name) return
    onCreateGroup(name)
    setGroupName("")
    setFormOpen(false)
  }

  return (
    <div>
      {/* 섹션 헤더 */}
      <div className="flex items-center justify-between pl-[16px] pr-[12px] mb-2">
        <span className="text-[16px] font-medium text-[#ababab] tracking-[-1.28px] leading-none">
          그룹
        </span>
        <div className="flex items-center gap-2">
          <button
            title="그룹 추가"
            onClick={() => setFormOpen((v) => !v)}
            className="opacity-60 hover:opacity-100 text-[#ababab] cursor-pointer"
          >
            <Plus className="size-[17px]" />
          </button>
          <button
            title={
              sort === "newest"
                ? "그룹 내 세션 최신순 정렬 (클릭 시 오래된순)"
                : "그룹 내 세션 오래된순 정렬 (클릭 시 최신순)"
            }
            onClick={toggleSort}
            className="opacity-60 hover:opacity-100 cursor-pointer"
          >
            <img
              src="/icons/sort-vertical-02.svg"
              alt="정렬"
              className={`size-[17px] transition-transform duration-200 ${
                sort === "oldest" ? "rotate-180" : ""
              }`}
            />
          </button>
        </div>
      </div>

      {/* 그룹 생성 폼 */}
      {formOpen && (
        <div className="flex gap-1 pl-[16px] pr-[12px] pb-2">
          <input
            autoFocus
            value={groupName}
            onChange={(e) => setGroupName(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") submitGroup()
              if (e.key === "Escape") setFormOpen(false)
            }}
            placeholder="그룹 이름"
            className="flex-1 h-[36px] bg-[#191919] border border-[#2e2e2e] rounded-lg px-2.5 text-sm text-white placeholder:text-[#555] outline-none focus:border-white/30"
          />
          <button
            onClick={submitGroup}
            className="h-[36px] px-3 rounded-lg bg-white/10 text-sm text-white hover:bg-white/20 transition-colors cursor-pointer"
          >
            추가
          </button>
        </div>
      )}

      {/* 그룹 목록 */}
      <ul className="space-y-[2px]">
        {groups.length === 0 && !formOpen && (
          <li className="pl-[16px] py-2 text-xs text-[#555]">
            + 버튼으로 세션 그룹을 만들어 보세요
          </li>
        )}
        {groups.map((group) => {
          const groupSessions = sessions
            .filter(
              (s) =>
                s.groupId === group.id &&
                matchesQuery(s.title, searchQuery)
            )
            .sort(makeByDate(sort))

          return (
            <li key={group.id}>
              {/* 그룹 헤더 */}
              <div className="group/header flex items-center h-[36px] pl-[16px] pr-[12px]">
                <span className="text-xs text-[#777] truncate">
                  {group.name}
                </span>
                <span className="text-[10px] text-[#555] ml-1.5">
                  {groupSessions.length}
                </span>
                <button
                  title="그룹 삭제 (소속 세션은 채팅 및 작업으로 이동)"
                  onClick={() => onDeleteGroup(group.id)}
                  className="ml-auto p-1 rounded opacity-0 group-hover/header:opacity-100 hover:bg-white/10 text-[#555] hover:text-red-400 transition-opacity cursor-pointer"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>

              {/* 그룹 내 세션들 */}
              <ul className="space-y-[2px]">
                {groupSessions.map((s) => (
                  <SessionRow
                    key={s.id}
                    session={s}
                    groups={groups}
                    activeSessionId={activeSessionId}
                    grouped
                    onSelectSession={onSelectSession}
                    onMoveSession={onMoveSession}
                    onDeleteSession={onDeleteSession}
                  />
                ))}
                {groupSessions.length === 0 && (
                  <li className="pl-[30px] py-1.5 text-xs text-[#555]">
                    빈 그룹입니다
                  </li>
                )}
              </ul>
            </li>
          )
        })}
      </ul>
    </div>
  )
}
