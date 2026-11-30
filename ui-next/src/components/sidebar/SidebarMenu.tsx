"use client"

/**
 * SidebarMenu
 * - 새로운 세션 버튼 + 검색 토글/인풋만 담당
 */
import { useState } from "react"

interface SidebarMenuProps {
  onNewSession: () => void
  /** 검색어 변경 시 상위로 전달 (세션 필터링용) */
  onSearchChange: (query: string) => void
}

export default function SidebarMenu({
  onNewSession,
  onSearchChange,
}: SidebarMenuProps) {
  const [searchOpen, setSearchOpen] = useState(false)

  return (
    <div className="mt-[79px] px-[12px] space-y-[1px]">
      {/* 새로운 세션 (활성) */}
      <button
        onClick={onNewSession}
        className="w-full h-[50px] flex items-center bg-[#191919] rounded-[12px] px-[13px] gap-[8px] cursor-pointer"
      >
        <img src="/icons/edit-02.svg" alt="" className="size-[17px] shrink-0" />
        <span className="text-[16px] font-medium text-white tracking-[-1.28px] leading-none">
          새로운 세션
        </span>
      </button>

      {/* 내용 검색 */}
      <button
        onClick={() => setSearchOpen((v) => !v)}
        className="w-full h-[50px] flex items-center rounded-[12px] px-[13px] gap-[8px] hover:bg-[#191919] transition-colors cursor-pointer"
      >
        <img src="/icons/search-01.svg" alt="" className="size-[17px] shrink-0" />
        <span className="text-[16px] font-medium text-[#ababab] tracking-[-1.28px] leading-none">
          내용 검색
        </span>
      </button>

      {searchOpen && (
        <div className="pt-1">
          <input
            autoFocus
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="세션 검색..."
            className="w-full h-[40px] bg-[#191919] border border-[#2e2e2e] rounded-[12px] px-3 text-sm text-white placeholder:text-[#555] outline-none focus:border-white/30 transition-colors"
          />
        </div>
      )}
    </div>
  )
}
