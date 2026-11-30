/**
 * sidebar 공통 유틸리티
 * - 순수 함수/타입만 담당 (React 없음)
 */
import type { Session } from "@/types"

/** 정렬 순서 */
export type SortOrder = "newest" | "oldest"

/** ISO 문자열 → "2026.11.23." 형식 (표시용) */
export function formatDate(iso?: string): string {
  if (!iso) return ""
  const d = new Date(iso)
  if (isNaN(d.getTime())) return ""
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, "0")
  const day = String(d.getDate()).padStart(2, "0")
  return `${y}.${m}.${day}.`
}

/** createdAt 기준 정렬 함수 팩토리 (createdAt 없는 구버전 데이터는 맨 뒤) */
export function makeByDate(order: SortOrder) {
  return (a: Session, b: Session) => {
    const ta = a.createdAt ? new Date(a.createdAt).getTime() : 0
    const tb = b.createdAt ? new Date(b.createdAt).getTime() : 0
    return order === "newest" ? tb - ta : ta - tb
  }
}

/** 검색어 매칭 (대소문자 무시) */
export function matchesQuery(title: string, query: string): boolean {
  return title.toLowerCase().includes(query.toLowerCase())
}
