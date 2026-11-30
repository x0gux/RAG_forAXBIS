"use client"

/**
 * SourcesCollapsible
 * - 답변 하단의 근거 목록 접기/펼치기 UI만 담당
 * - A 서버의 출처 형식(문서명 · 페이지 · 절 경로 · 줄 범위)을 표시한다
 */
import { useState } from "react"
import { ChevronDown, FileText } from "lucide-react"
import type { Source } from "@/types"

interface SourcesCollapsibleProps {
  sources: Source[]
}

/** 근거 한 건의 위치 표기 (ui/chat.py와 같은 형식) */
function formatLocation(source: Source): string {
  const parts: string[] = []
  if (source.page_number) parts.push(`${source.page_number}페이지`)
  if (source.section_path?.length) parts.push(source.section_path.join(" > "))
  if (source.line_start && source.line_end) {
    parts.push(`${source.line_start}–${source.line_end}줄`)
  }
  return parts.join(" · ")
}

export default function SourcesCollapsible({ sources }: SourcesCollapsibleProps) {
  const [open, setOpen] = useState(false)

  return (
    <div className="mt-3 pt-2.5 border-t border-[#2e2e2e]/70">
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex items-center gap-1.5 text-xs text-[#777] hover:text-[#ababab] transition-colors cursor-pointer"
      >
        <ChevronDown
          className={`w-3.5 h-3.5 transition-transform duration-200 ${
            open ? "rotate-180" : ""
          }`}
        />
        <span>근거 문서 {sources.length}개</span>
      </button>

      {open && (
        <ul className="mt-2.5 space-y-2">
          {sources.map((src, i) => (
            <li key={`${src.chunk_id}-${i}`} className="flex gap-2">
              <FileText className="w-3 h-3 mt-0.5 text-[#555] shrink-0" />
              <div className="min-w-0">
                <p className="text-[11px] text-[#666]">
                  {src.title}
                  {formatLocation(src) && ` · ${formatLocation(src)}`}
                </p>
                <p className="text-[11px] text-[#888] mt-0.5 leading-relaxed whitespace-pre-wrap">
                  {src.content}
                </p>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
