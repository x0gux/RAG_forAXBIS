import type { Metadata } from "next"
import "./globals.css"

export const metadata: Metadata = {
  title: "AXBIS 매뉴얼 RAG",
  description: "장비 매뉴얼 검색·근거 기반 답변 시스템",
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="ko">
      <head>
        <link
          rel="stylesheet"
          as="style"
          crossOrigin="anonymous"
          href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css"
        />
      </head>
      <body className="bg-[#121212] antialiased" style={{ fontFamily: "'Pretendard Variable', Pretendard, -apple-system, sans-serif" }}>
        {children}
      </body>
    </html>
  )
}
