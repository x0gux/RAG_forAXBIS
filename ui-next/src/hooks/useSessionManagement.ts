/**
 * useSessionManagement 훅
 * - 세션/그룹 상태 관리 (CRUD)
 * - localStorage 지속성 (hydration 안전 패턴)
 * - 활성 세션 ID 관리
 *
 * ⚠️ Hydration 안전성:
 * useState 초기화에서 localStorage를 읽으면 서버(빈 배열)와
 * 클라이언트(localStorage 데이터)의 첫 렌더가 달라져
 * "Expected server HTML to contain a matching <div> in <li>" 에러 발생.
 * → 초기값은 항상 [] 로 시작하고, useEffect(마운트 후)에서 복원.
 */
import { useState, useEffect, useCallback } from "react"
import type { Session, Group } from "@/types"
import { generateUUID } from "@/hooks/useUUID"

const SESSIONS_KEY = "axia_sessions"
const GROUPS_KEY = "axia_groups"

export interface UseSessionManagementResult {
  sessions: Session[]
  groups: Group[]
  activeSessionId: string
  setActiveSessionId: React.Dispatch<React.SetStateAction<string>>
  activeSession: Session | undefined
  updateSession: (id: string, fn: (s: Session) => Session) => void
  newSession: () => Session
  deleteSession: (id: string) => void
  createGroup: (name: string) => Group
  deleteGroup: (groupId: string) => void
  moveSession: (sessionId: string, groupId: string | null) => void
}

// localStorage 읽기 (반드시 클라이언트에서만 호출)
const loadFromStorage = <T,>(key: string): T[] => {
  try {
    const stored = localStorage.getItem(key)
    return stored ? JSON.parse(stored) : []
  } catch {
    return []
  }
}

export const useSessionManagement = (): UseSessionManagementResult => {
  // 서버/클라이언트 첫 렌더가 일치하도록 항상 빈 배열로 시작
  const [sessions, setSessions] = useState<Session[]>([])
  const [groups, setGroups] = useState<Group[]>([])
  const [activeSessionId, setActiveSessionId] = useState("")
  const [hydrated, setHydrated] = useState(false)

  // 마운트(hydration) 후 localStorage 복원 → 두 번째 렌더에서 실제 데이터 표시
  useEffect(() => {
    setSessions(loadFromStorage<Session>(SESSIONS_KEY))
    setGroups(loadFromStorage<Group>(GROUPS_KEY))
    setHydrated(true)
  }, [])

  // localStorage 지속화 — 복원 직전에 빈 값으로 덮어쓰지 않도록 hydrated 이후에만
  useEffect(() => {
    if (!hydrated || typeof window === "undefined") return
    try {
      localStorage.setItem(SESSIONS_KEY, JSON.stringify(sessions))
      localStorage.setItem(GROUPS_KEY, JSON.stringify(groups))
    } catch {
      // 저장 실패 시 무시 (스토리지 용량 등)
    }
  }, [sessions, groups, hydrated])

  const activeSession = sessions.find((s) => s.id === activeSessionId)

  const updateSession = useCallback(
    (id: string, fn: (s: Session) => Session) => {
      setSessions((prev) => prev.map((s) => (s.id === id ? fn(s) : s)))
    },
    []
  )

  /**
   * 새 세션 생성.
   * - 현재 활성 세션이 "새로운 세션" 제목의 빈 상태(메시지 0개)면
   *   새로 만들지 않고 그 세션을 그대로 재사용 (중복 빈 세션 방지)
   * - 실제 대화가 있는 세션을 보고 있을 때만 새 세션 생성
   */
  const newSession = useCallback((): Session => {
    const current = sessions.find((s) => s.id === activeSessionId)
    if (
      current &&
      current.messages.length === 0 &&
      current.title === "새로운 세션"
    ) {
      return current
    }

    const session: Session = {
      id: generateUUID(),
      title: "새로운 세션",
      groupId: null,
      messages: [],
      createdAt: new Date().toISOString(),
    }
    setSessions((prev) => [session, ...prev])
    setActiveSessionId(session.id)
    return session
  }, [sessions, activeSessionId])

  const deleteSession = useCallback((id: string) => {
    setSessions((prev) => prev.filter((s) => s.id !== id))
    setActiveSessionId((current) => (current === id ? "" : current))
  }, [])

  const createGroup = useCallback((name: string): Group => {
    const group: Group = { id: generateUUID(), name }
    setGroups((prev) => [...prev, group])
    return group
  }, [])

  // 그룹 삭제: 소속 세션은 전부 채팅 및 작업(미분류)으로 이동
  const deleteGroup = useCallback((groupId: string) => {
    setSessions((prev) =>
      prev.map((s) => (s.groupId === groupId ? { ...s, groupId: null } : s))
    )
    setGroups((prev) => prev.filter((g) => g.id !== groupId))
  }, [])

  const moveSession = useCallback(
    (sessionId: string, groupId: string | null) => {
      updateSession(sessionId, (s) => ({ ...s, groupId }))
    },
    [updateSession]
  )

  return {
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
  }
}