/**
 * Next.js 설정
 * - output: "export"로 `npm run build` 시 ui-next/out에 정적 파일을 만든다
 *   → FastAPI가 이 폴더를 StaticFiles로 직접 서빙하므로 같은 origin에서
 *     상대경로 /api/v1 호출과 세션 쿠키가 그대로 동작한다
 * - rewrite 프록시는 정적 export와 양립하지 않아 개발 서버(next dev)에서만 정의한다
 * - BACKEND_INTERNAL_URL은 A 서버 config/settings.json의 server_url과 일치시킨다
 */

/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "export",
}

if (process.env.NODE_ENV === "development") {
  const BACKEND_URL = process.env.BACKEND_INTERNAL_URL || "http://127.0.0.1:8000"
  nextConfig.rewrites = async () => [
    {
      source: "/health",
      destination: `${BACKEND_URL}/health`,
    },
    {
      source: "/api/v1/:path*",
      destination: `${BACKEND_URL}/api/v1/:path*`,
    },
  ]
}

module.exports = nextConfig
