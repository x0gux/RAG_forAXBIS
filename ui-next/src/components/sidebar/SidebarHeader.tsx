"use client"

/**
 * SidebarHeader
 * - 로고 + 설정/사이드바 접기 버튼 UI만 담당
 */
interface SidebarHeaderProps {
  onOpenSettings: () => void
  onToggleSidebar: () => void
}

export default function SidebarHeader({
  onOpenSettings,
  onToggleSidebar,
}: SidebarHeaderProps) {
  return (
    <div className="flex items-center justify-between pl-[25px] pr-[24px] pt-[25px] pb-[10px]">
      <img
        src="/icons/logo-axia.svg"
        alt="Axia"
        className="h-[31.5px] w-auto select-none"
      />
      <div className="flex items-center gap-[10px]">
        <button
          onClick={onOpenSettings}
          title="설정"
          className="size-[17px] opacity-80 hover:opacity-100 transition-opacity cursor-pointer"
        >
          <img src="/icons/settings.svg" alt="설정" className="size-full" />
        </button>
        <button
          onClick={onToggleSidebar}
          title="사이드바 접기"
          className="size-[17px] opacity-80 hover:opacity-100 transition-opacity cursor-pointer"
        >
          <img src="/icons/layout-left.svg" alt="사이드바 접기" className="size-full" />
        </button>
      </div>
    </div>
  )
}
