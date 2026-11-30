/**
 * UUID v4 생성 유틸리티
 * - Node.js 17+ / 현대 브라우저: crypto.randomUUID() 사용
 * - 폴리필이 필요한 환경: Math.random() 기반 생성
 * - 순수 함수이므로 어디서든 안전하게 호출 가능
 */
export function generateUUID(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID()
  }
  // Math.random 기반 UUID v4 (모든 환경 호환)
  const s4 = () =>
    Math.floor((1 + Math.random()) * 0x10000).toString(16).substring(1)
  return `${s4()}${s4()}-${s4()}-4${s4()}-${s4()}-${s4()}${s4()}${s4()}`
}