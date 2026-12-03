"use client"

import { useEffect, useRef, useState } from "react"
import { CheckCircle, FileText, Loader2, Upload } from "lucide-react"
import type { UseLlmConnectionResult } from "@/hooks/useLlmConnection"
import type { ManualSource, ManualSummary, Provider } from "@/types"

interface SettingsModalProps {
  isOpen: boolean
  onClose: () => void
  /** A 서버 LLM 연결 상태와 동작 (useLlmConnection) */
  llm: UseLlmConnectionResult
  uploading: boolean
  /** 현재 등록 중인 데이터 폴더 파일 이름 */
  importing: string | null
  /** 등록되어 검색 대상에 포함된 매뉴얼 목록 (서버 조회) */
  registeredManuals: ManualSummary[]
  /** 데이터 폴더의 Markdown 파일 목록과 등록 여부 (서버 조회) */
  manualSources: ManualSource[]
  onManualUpload: (file: File) => void
  onManualSourceImport: (filename: string) => void
}

const KEY_PLACEHOLDERS: Record<string, string> = {
  openai: "sk-...",
  anthropic: "sk-ant-...",
  gemini: "AIza...",
  nvidia: "nvapi-...",
}

/**
 * 설정 모달
 * - 일반 탭: A 서버 계약의 LLM 연결 절차 (제공자 → 키 → 연결 → 모델·추론 수준)
 * - 데이터 탭: Markdown·PDF 매뉴얼 등록 (POST /manuals, 단일 .md·.pdf 파일)
 */
export default function SettingsModal({
  isOpen,
  onClose,
  llm,
  uploading,
  importing,
  registeredManuals,
  manualSources,
  onManualUpload,
  onManualSourceImport,
}: SettingsModalProps) {
  const [tab, setTab] = useState<"general" | "data">("general")
  const fileInputRef = useRef<HTMLInputElement>(null)

  // ESC 키로 닫기
  useEffect(() => {
    if (!isOpen) return
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose()
    }
    window.addEventListener("keydown", handler)
    return () => window.removeEventListener("keydown", handler)
  }, [isOpen, onClose])

  if (!isOpen) return null

  const selectedModel = llm.models.find((m) => m.id === llm.modelId) ?? null
  const connecting = llm.state === "connecting"

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* 백드롭 */}
      <div
        className="absolute inset-0 bg-black/70 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* 모달 컨테이너 */}
      <div className="relative w-full max-w-md p-4">
        <div className="bg-[#191919] rounded-2xl shadow-2xl border border-[#2e2e2e] overflow-hidden">
          {/* 모달 헤더 */}
          <div className="px-6 pt-5 pb-0">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-medium text-white tracking-[-0.5px]">설정</h3>
              <button
                onClick={onClose}
                className="w-8 h-8 rounded-lg hover:bg-[#2e2e2e] flex items-center justify-center text-[#ababab] hover:text-white transition-colors"
              >
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
                  <path d="M4 4l8 8M12 4l-8 8" />
                </svg>
              </button>
            </div>
            {/* 탭 */}
            <div className="flex gap-1 -mb-px">
              <button
                onClick={() => setTab("general")}
                className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 cursor-pointer ${
                  tab === "general"
                    ? "text-white border-white"
                    : "text-[#666] border-transparent hover:text-[#ababab]"
                }`}
              >
                AI 연결
              </button>
              <button
                onClick={() => setTab("data")}
                className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 cursor-pointer ${
                  tab === "data"
                    ? "text-white border-white"
                    : "text-[#666] border-transparent hover:text-[#ababab]"
                }`}
              >
                매뉴얼 등록
              </button>
            </div>
          </div>

          {/* ===== AI 연결 탭 ===== */}
          {tab === "general" && (
            <div className="px-6 py-5 space-y-5 max-h-[60vh] overflow-y-auto">
              {/* 서버 측 설정 오류 (키 미등록 등) */}
              {llm.connectionError && (
                <div className="rounded-xl border border-[#f59e0b]/40 bg-[#f59e0b]/10 px-3 py-2.5 text-xs text-[#fbbf24]">
                  {llm.connectionError}
                </div>
              )}

              {/* 제공자 선택 */}
              <div className="space-y-2">
                <label className="text-xs font-medium text-[#ababab] tracking-wide">
                  AI 제공자
                </label>
                <select
                  value={llm.provider ?? ""}
                  onChange={(e) => llm.selectProvider(e.target.value as Provider)}
                  className="w-full border border-[#2e2e2e] rounded-xl px-3 py-2.5 text-sm text-white bg-[#121212] focus:ring-2 focus:ring-white/20 focus:border-white/40 outline-none transition-all appearance-none cursor-pointer"
                >
                  {llm.providers.length === 0 && <option value="">제공자 없음</option>}
                  {llm.providers.map((p) => (
                    <option key={p.provider} value={p.provider} className="bg-[#191919]">
                      {p.label}
                      {p.configured ? " · 등록 키" : ""}
                    </option>
                  ))}
                </select>
              </div>

              {/* API 키 입력 */}
              <div className="space-y-2">
                <label className="text-xs font-medium text-[#ababab] tracking-wide">
                  API 키{" "}
                  {llm.provider && (
                    <span className="text-[#666]">· {KEY_PLACEHOLDERS[llm.provider]}</span>
                  )}
                </label>
                <input
                  type="password"
                  value={llm.apiKey}
                  onChange={(e) => llm.changeApiKey(e.target.value)}
                  placeholder={
                    llm.provider ? KEY_PLACEHOLDERS[llm.provider] : "제공자를 먼저 선택하세요"
                  }
                  className="w-full border border-[#2e2e2e] rounded-xl px-3 py-2.5 text-sm text-white bg-[#121212] placeholder:text-[#555] focus:ring-2 focus:ring-white/20 focus:border-white/40 outline-none transition-all"
                />
                {llm.configured && (
                  <p className="text-xs text-[#666]">
                    서버에 등록된 키가 있습니다. 입력란을 비워 두면 등록된 키를 사용합니다.
                  </p>
                )}
                <p className="text-xs text-[#666]">
                  입력한 키는 이 브라우저 세션에서만 사용되며 저장되지 않습니다.
                </p>
              </div>

              {/* 연결 버튼 + 오류 */}
              <div className="space-y-2">
                <button
                  onClick={llm.connect}
                  disabled={connecting || !llm.provider || (!llm.apiKey && !llm.configured)}
                  className="w-full h-[46px] flex items-center justify-center gap-2 rounded-xl bg-white text-black text-sm font-medium hover:bg-white/90 transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
                >
                  {connecting ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      <span>사용 가능한 모델을 확인하고 있습니다...</span>
                    </>
                  ) : (
                    <span>연결</span>
                  )}
                </button>
                {llm.connectError && (
                  <p className="text-xs text-red-400">{llm.connectError}</p>
                )}
              </div>

              {/* 연결 완료 후: 모델·추론 수준 선택 */}
              {llm.models.length > 0 && (
                <div className="space-y-4 pt-1 border-t border-[#2e2e2e]">
                  <div className="space-y-2">
                    <label className="text-xs font-medium text-[#ababab] tracking-wide">
                      모델
                    </label>
                    <select
                      value={llm.modelId ?? ""}
                      onChange={(e) => llm.selectModel(e.target.value)}
                      className="w-full border border-[#2e2e2e] rounded-xl px-3 py-2.5 text-sm text-white bg-[#121212] focus:ring-2 focus:ring-white/20 focus:border-white/40 outline-none transition-all appearance-none cursor-pointer"
                    >
                      {llm.models.map((m) => (
                        <option key={m.id} value={m.id} className="bg-[#191919]">
                          {m.label}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="space-y-2">
                    <label className="text-xs font-medium text-[#ababab] tracking-wide">
                      추론 수준
                    </label>
                    <select
                      value={llm.effort ?? ""}
                      onChange={(e) => llm.selectEffort(e.target.value || null)}
                      disabled={llm.efforts.length === 0}
                      className="w-full border border-[#2e2e2e] rounded-xl px-3 py-2.5 text-sm text-white bg-[#121212] focus:ring-2 focus:ring-white/20 focus:border-white/40 outline-none transition-all appearance-none cursor-pointer disabled:opacity-50"
                    >
                      <option value="" className="bg-[#191919]">
                        자동 (모델 기본값)
                      </option>
                      {llm.efforts.map((level) => (
                        <option key={level} value={level} className="bg-[#191919]">
                          {level}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ===== 매뉴얼 등록 탭 ===== */}
          {tab === "data" && (
            <div className="px-6 py-5 space-y-6 max-h-[60vh] overflow-y-auto">
              {/* 데이터 폴더 파일 */}
              <div className="space-y-2">
                <label className="text-xs font-medium text-[#ababab] tracking-wide">
                  데이터 폴더 파일 <span className="text-[#666]">· 클릭하여 등록</span>
                </label>
                <div className="border border-[#2e2e2e] rounded-xl bg-[#121212] divide-y divide-[#2e2e2e] overflow-hidden">
                  {manualSources.length === 0 && (
                    <p className="px-3 py-3 text-xs text-[#555]">
                      데이터 폴더에 Markdown 파일이 없습니다
                    </p>
                  )}
                  {manualSources.map((source) => (
                    <button
                      key={source.filename}
                      onClick={() => {
                        if (!source.registered && importing === null && !uploading) {
                          onManualSourceImport(source.filename)
                        }
                      }}
                      disabled={source.registered || importing !== null || uploading}
                      className="w-full flex items-center justify-between px-3 py-2.5 hover:bg-white/5 transition-colors disabled:cursor-default text-left"
                    >
                      <div className="flex items-center gap-2 min-w-0">
                        <FileText className="w-3.5 h-3.5 text-[#666] shrink-0" />
                        <span className="text-sm text-[#ababab] truncate">{source.filename}</span>
                      </div>
                      {source.registered ? (
                        <span className="flex items-center gap-1 text-xs text-[#555] ml-2 shrink-0">
                          <CheckCircle className="w-3.5 h-3.5 text-green-500" />
                          등록됨
                        </span>
                      ) : (
                        <span className="text-xs text-[#555] ml-2 shrink-0 flex items-center gap-1">
                          {importing === source.filename ? (
                            <Loader2 className="w-3.5 h-3.5 animate-spin" />
                          ) : (
                            <Upload className="w-3.5 h-3.5" />
                          )}
                          {(source.size_bytes / 1024).toFixed(1)} KB
                        </span>
                      )}
                    </button>
                  ))}
                </div>
                <p className="text-xs text-[#666]">
                  이미 등록된 파일은 다시 색인되지 않습니다. 등록에는 AI API 키가 필요하지 않습니다.
                </p>
              </div>

              {/* 매뉴얼 업로드 */}
              <div className="space-y-2">
                <label className="text-xs font-medium text-[#ababab] tracking-wide">
                  매뉴얼 업로드
                </label>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".md,.pdf"
                  className="hidden"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) onManualUpload(file)
                    e.target.value = ""
                  }}
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  disabled={uploading}
                  className="w-full h-[46px] flex items-center justify-center gap-2 rounded-xl border border-dashed border-[#2e2e2e] bg-[#121212] text-sm font-medium text-[#ababab] hover:text-white hover:border-white/30 transition-colors disabled:opacity-50 cursor-pointer"
                >
                  {uploading ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      <span>색인을 진행하고 있습니다...</span>
                    </>
                  ) : (
                    <>
                      <Upload className="w-4 h-4" />
                      <span>매뉴얼 파일 선택 (.md, .pdf)</span>
                    </>
                  )}
                </button>
                <p className="text-xs text-[#666]">
                  파일명이 문서명으로 사용되고 제조사·모델·버전은 원문에서 자동 추출됩니다.
                </p>
              </div>

              {/* 등록된 매뉴얼 — 이미 검색 대상 */}
              <div className="space-y-2">
                <label className="text-xs font-medium text-[#ababab] tracking-wide">
                  등록된 매뉴얼 <span className="text-[#666]">· {registeredManuals.length}개 검색 대상</span>
                </label>
                <div className="border border-[#2e2e2e] rounded-xl bg-[#121212] divide-y divide-[#2e2e2e] overflow-hidden">
                  {registeredManuals.length === 0 && (
                    <p className="px-3 py-3 text-xs text-[#555]">
                      아직 등록된 매뉴얼이 없습니다
                    </p>
                  )}
                  {registeredManuals.map((manual) => (
                    <div key={manual.manual_id} className="flex items-center gap-2 px-3 py-2.5">
                      <CheckCircle className="w-3.5 h-3.5 text-green-500 shrink-0" />
                      <div className="min-w-0">
                        <p className="text-sm text-[#ababab] truncate">{manual.title}</p>
                        <p className="text-[10px] text-[#555] truncate">{manual.source_filename}</p>
                      </div>
                    </div>
                  ))}
                </div>
                <p className="text-xs text-[#666]">
                  이 목록의 매뉴얼은 이미 색인되어 있어 다시 임베딩하지 않습니다.
                </p>
              </div>
            </div>
          )}

          {/* 모달 푸터 */}
          <div className="px-6 py-4 border-t border-[#2e2e2e] flex items-center justify-between">
            <span className="text-xs text-[#666] flex items-center gap-1.5">
              <FileText className="w-3 h-3" />
              {llm.connected && selectedModel
                ? `연결됨 · ${selectedModel.label}`
                : "LLM을 연결하면 질문할 수 있습니다"}
            </span>
            <button
              onClick={onClose}
              className="px-4 py-2 text-sm font-medium text-white bg-white/10 border border-[#2e2e2e] rounded-xl hover:bg-white/20 transition-colors cursor-pointer"
            >
              닫기
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
