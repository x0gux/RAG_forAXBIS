"use client"

/**
 * Sidebar (조립 컴포넌트)
 * - 하위 컴포넌트들을 와이어링하는 것만 담당
 * - 개별 UI/로직은 각 하위 컴포넌트 참조:
 *   - SidebarHeader    → 로고 + 설정/접기 버튼
 *   - SidebarMenu      → 새 세션 버튼 + 검색
 *   - GroupSection     → 그룹 목록 (생성/정렬/삭제)
 *   - UngroupedSection → 채팅 및 작업 목록
 *   - SessionRow       → 개별 세션 행 (이동 메뉴 포함)
 */
import { useState } from "react"
import type { Session, Group } from "@/types"
import SidebarHeader from "./SidebarHeader"
import SidebarMenu from "./SidebarMenu"
import GroupSection from "./GroupSection"
import UngroupedSection from "./UngroupedSection"

interface SidebarProps {
  groups: Group[]
  sessions: Session[]
  activeSessionId: string
  onSelectSession: (id: string) => void
  onNewSession: () => void
  onCreateGroup: (name: string) => void
  onMoveSession: (sessionId: string, groupId: string | null) => void
  onDeleteSession: (id: string) => void
  /** 그룹 삭제: 소속 세션은 채팅 및 작업으로 이동 */
  onDeleteGroup: (id: string) => void
  onOpenSettings: () => void
  /** 사이드바 접기 */
  onToggleSidebar: () => void
}

export default function Sidebar({
  groups,
  sessions,
  activeSessionId,
  onSelectSession,
  onNewSession,
  onCreateGroup,
  onMoveSession,
  onDeleteSession,
  onDeleteGroup,
  onOpenSettings,
  onToggleSidebar,
}: SidebarProps) {
  const [searchQuery, setSearchQuery] = useState("")

  return (
    <div className="w-[350px] shrink-0 h-screen bg-[#121212] border-r border-[#2e2e2e] flex flex-col overflow-hidden">
      {/* 헤더 */}
      <SidebarHeader
        onOpenSettings={onOpenSettings}
        onToggleSidebar={onToggleSidebar}
      />

      {/* 메뉴 (새 세션 + 검색) */}
      <SidebarMenu
        onNewSession={onNewSession}
        onSearchChange={setSearchQuery}
      />

      {/* 스크롤 영역: 그룹 / 채팅 및 작업 */}
      <div className="flex-1 overflow-y-auto no-scrollbar px-[12px] mt-[60px] pb-4 space-y-[48px]">
        <GroupSection
          groups={groups}
          sessions={sessions}
          activeSessionId={activeSessionId}
          searchQuery={searchQuery}
          onSelectSession={onSelectSession}
          onCreateGroup={onCreateGroup}
          onMoveSession={onMoveSession}
          onDeleteSession={onDeleteSession}
          onDeleteGroup={onDeleteGroup}
        />
        <UngroupedSection
          sessions={sessions}
          activeSessionId={activeSessionId}
          searchQuery={searchQuery}
          onSelectSession={onSelectSession}
          onMoveSession={onMoveSession}
          onDeleteSession={onDeleteSession}
        />
      </div>
    </div>
  )
}
