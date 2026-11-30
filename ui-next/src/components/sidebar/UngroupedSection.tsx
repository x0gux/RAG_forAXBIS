"use client"

/**
 * UngroupedSection
 * - 그룹에 속하지 않은 세션("채팅 및 작업") 섹션만 담당
 */
import { useState } from "react"
import type { Session } from "@/types"
import SessionRow from "./SessionRow"
import { makeByDate, matchesQuery, type SortOrder } from "./utils"

interface UngroupedSectionProps {
  sessions: Session[]
  activeSessionId: string
  searchQuery: string
  onSelectSession: (id: string) => void
  onMoveSession: (sessionId: string, groupId: string | null) => void
  onDeleteSession: (id: string) => void
}

export default function UngroupedSection({
  sessions,
  activeSessionId,
  searchQuery,
  onSelectSession,
  onMoveSession,
  onDeleteSession,
}: UngroupedSectionProps) {
  const [sort, setSort] = useState<SortOrder>("newest")

  const toggleSort = () =>
    setSort((o) => (o === "newest" ? "oldest" : "newest"))

  const ungrouped = sessions
    .filter((s) => s.groupId === null && matchesQuery(s.title, searchQuery))
    .sort(makeByDate(sort))

  return (
    <div>
      {/* 섹션 헤더 */}
      <div className="flex items-center justify-between pl-[16px] pr-[12px] mb-2">
        <span className="text-[16px] font-medium text-[#ababab] tracking-[-1.28px] leading-none">
          채팅 및 작업
        </span>
        <button
          title={
            sort === "newest"
              ? "최신순 정렬 (클릭 시 오래된순)"
              : "오래된순 정렬 (클릭 시 최신순)"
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

      {/* 미분류 세션 목록 */}
      <ul className="space-y-[2px]">
        {ungrouped.length === 0 && (
          <li className="pl-[16px] py-2 text-xs text-[#555]">
            {sessions.length === 0
              ? "새로운 세션을 시작해 보세요"
              : "검색 결과가 없습니다"}
          </li>
        )}
        {ungrouped.map((s) => (
          <SessionRow
            key={s.id}
            session={s}
            groups={[]}
            activeSessionId={activeSessionId}
            grouped={false}
            onSelectSession={onSelectSession}
            onMoveSession={onMoveSession}
            onDeleteSession={onDeleteSession}
          />
        ))}
      </ul>
    </div>
  )
}
