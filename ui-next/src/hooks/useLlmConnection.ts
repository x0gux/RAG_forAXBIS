/**
 * useLlmConnection 훅
 * - A 서버의 LLM 연결 절차를 관리한다:
 *   제공자 조회 → 제공자·키 선택 → 모델 조회 → 모델·추론 수준 선택
 * - ui/chat.py(Streamlit)의 연결 흐름을 그대로 옮긴 것으로,
 *   제공자나 키가 바뀌면 이전 모델·추론 수준을 다음 요청에 전달하지 않는다
 * - API 키는 이 훅 상태(브라우저 세션)에만 존재하며 저장하지 않는다
 */
import { useCallback, useEffect, useState } from "react"
import { fetchLlmModels, fetchLlmProviders, getApiErrorMessage } from "@/services/api"
import type {
  LLMModelOption,
  LLMProviderOption,
  LLMSelection,
  OpenAIModelOption,
  Provider,
} from "@/types"

/** 연결 진행 상태 */
export type ConnectionState = "idle" | "connecting" | "connected" | "error"

export interface UseLlmConnectionResult {
  /** 서버에서 조회한 제공자 목록 */
  providers: LLMProviderOption[]
  connectionError: string | null
  provider: Provider | null
  selectProvider: (value: Provider) => void
  apiKey: string
  changeApiKey: (value: string) => void
  /** 선택한 제공자에 등록된 키가 있는지 (키 입력 없이 연결 가능) */
  configured: boolean
  state: ConnectionState
  connectError: string | null
  connect: () => Promise<void>
  models: LLMModelOption[]
  modelId: string | null
  selectModel: (id: string) => void
  effort: string | null
  selectEffort: (value: string | null) => void
  /** 현재 선택 모델이 지원하는 추론 수준 목록 */
  efforts: string[]
  /** 연결이 완료되어 질문을 보낼 수 있는지 */
  connected: boolean
  /** 현재 선택으로 POST /questions의 llm 필드를 만든다 (연결 전이면 null) */
  buildSelection: () => LLMSelection | null
}

export function useLlmConnection(): UseLlmConnectionResult {
  const [providers, setProviders] = useState<LLMProviderOption[]>([])
  const [provider, setProvider] = useState<Provider | null>(null)
  const [connectionError, setConnectionError] = useState<string | null>(null)
  const [apiKey, setApiKey] = useState("")
  const [models, setModels] = useState<LLMModelOption[]>([])
  const [modelId, setModelId] = useState<string | null>(null)
  const [effort, setEffort] = useState<string | null>(null)
  const [state, setState] = useState<ConnectionState>("idle")
  const [connectError, setConnectError] = useState<string | null>(null)

  // 마운트 시 제공자 목록 조회 → 기본 제공자 선택
  useEffect(() => {
    fetchLlmProviders()
      .then((res) => {
        setProviders(res.providers)
        setConnectionError(res.configuration_error)
        const first = res.default_provider ?? res.providers[0]?.provider ?? null
        setProvider(first)
      })
      .catch(() =>
        setConnectionError("서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.")
      )
  }, [])

  const selectedProviderOption =
    providers.find((item) => item.provider === provider) ?? null

  // 모델·추론 수준·연결 상태를 초기화한다 (제공자·키 변경 시 호출)
  const resetConnection = useCallback(() => {
    setModels([])
    setModelId(null)
    setEffort(null)
    setState("idle")
    setConnectError(null)
  }, [])

  // 제공자가 바뀌면 이전 제공자의 키도 함께 버린다 (ui/chat.py와 동일)
  const selectProvider = useCallback(
    (value: Provider) => {
      if (value === provider) return
      setProvider(value)
      setApiKey("")
      resetConnection()
    },
    [provider, resetConnection]
  )

  // 키가 바뀌면 이전 키로 조회한 모델 목록을 더는 신뢰할 수 없다
  const changeApiKey = useCallback(
    (value: string) => {
      setApiKey(value)
      resetConnection()
    },
    [resetConnection]
  )

  /** 입력한 키(또는 서버 등록 키)로 모델 목록을 조회한다 */
  const connect = useCallback(async () => {
    if (!provider) return
    setState("connecting")
    setConnectError(null)
    try {
      const credentials: { provider: Provider; api_key?: string } = { provider }
      if (apiKey.trim()) credentials.api_key = apiKey.trim()
      const res = await fetchLlmModels(credentials)
      setModels(res.models)
      setModelId(res.models[0]?.id ?? null)
      setEffort(null)
      if (res.models.length > 0) {
        setState("connected")
      } else {
        setState("error")
        setConnectError("사용 가능한 모델이 없습니다. 계정 권한을 확인해 주세요.")
      }
    } catch (error) {
      setState("error")
      setConnectError(getApiErrorMessage(error, "API 키와 제공자를 확인해 주세요."))
    }
  }, [provider, apiKey])

  const selectModel = useCallback(
    (id: string) => {
      setModelId(id)
      setEffort(null)
    },
    []
  )

  const selectEffort = useCallback((value: string | null) => {
    setEffort(value)
  }, [])

  const selectedModel = models.find((item) => item.id === modelId) ?? null
  const efforts = selectedModel
    ? selectedModel.provider === "openai"
      ? (selectedModel as OpenAIModelOption).reasoning_efforts
      : selectedModel.efforts
    : []

  /** 현재 선택으로 질문 요청의 llm 필드를 구성한다 */
  const buildSelection = useCallback((): LLMSelection | null => {
    if (state !== "connected" || !provider || !modelId) return null
    const apiKeyValue = apiKey.trim() || undefined
    if (provider === "openai") {
      return {
        provider,
        model: modelId,
        api_key: apiKeyValue,
        reasoning_effort: effort ?? undefined,
      }
    }
    if (provider === "anthropic") {
      return {
        provider,
        model: modelId,
        api_key: apiKeyValue,
        effort: effort ?? undefined,
      }
    }
    // Gemini·NVIDIA는 추론 수준 선택지가 없다
    return { provider, model: modelId, api_key: apiKeyValue }
  }, [state, provider, modelId, apiKey, effort])

  return {
    providers,
    connectionError,
    provider,
    selectProvider,
    apiKey,
    changeApiKey,
    configured: selectedProviderOption?.configured ?? false,
    state,
    connectError,
    connect,
    models,
    modelId,
    selectModel,
    effort,
    selectEffort,
    efforts,
    connected: state === "connected" && modelId !== null,
    buildSelection,
  }
}
