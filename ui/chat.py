"""질문을 제출하고 매뉴얼 근거 답변 또는 일반 답변을 표시한다."""

from urllib.parse import urlsplit

import httpx
import streamlit as st

from app.core.config import settings
from app.schemas import LLMModelsResponse, LLMProvidersResponse, QuestionResponse

conversation_cookies = st.session_state.setdefault("conversation_cookies", httpx.Cookies())
st.session_state.setdefault("llm_models", [])
st.session_state.setdefault("llm_connection", None)
st.session_state.setdefault("llm_input_provider", None)
page_url = urlsplit(st.context.url or str(settings.server_url))
api_url = f"{page_url.scheme}://{page_url.netloc}{settings.api_prefix}"
timeout = httpx.Timeout(settings.http_timeout, connect=settings.http_connect_timeout)

st.title("채팅")

if "llm_providers" not in st.session_state:
    try:
        response = httpx.get(f"{api_url}/llm/providers", timeout=timeout)
        response.raise_for_status()
    except httpx.HTTPStatusError:
        st.error("AI 제공자 설정을 불러오지 못했습니다.")
    except httpx.RequestError:
        st.error("서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.")
    else:
        st.session_state["llm_providers"] = LLMProvidersResponse.model_validate(response.json())

selection = None
if "llm_providers" in st.session_state:
    providers = st.session_state["llm_providers"]
    if providers.configuration_error:
        st.warning(providers.configuration_error)
    provider_labels = {item.provider: item.label for item in providers.providers}
    provider = st.segmented_control(
        "AI 제공자", options=list(provider_labels), required=True,
        default=providers.default_provider or providers.providers[0].provider,
        format_func=provider_labels.__getitem__, key="llm_provider", persist_state="session",
    )
    if provider != st.session_state["llm_input_provider"]:
        # 제공자가 바뀌면 이전 제공자의 키와 모델을 다음 요청에 전달하지 않는다.
        st.session_state["llm_api_key"] = ""
        st.session_state["llm_models"] = []
        st.session_state["llm_connection"] = None
        st.session_state["llm_input_provider"] = provider
        st.session_state.pop("llm_model", None)
        st.session_state.pop("llm_effort", None)
    api_key = st.text_input(
        "API 키", type="password", key="llm_api_key", persist_state="session",
        placeholder="선택한 제공자의 API 키를 입력하세요.",
    )
    configured = next(item.configured for item in providers.providers if item.provider == provider)
    if configured:
        st.caption("등록된 키가 있습니다. 입력란을 비워 두면 등록된 키를 사용합니다.")
    st.caption("입력한 키는 현재 세션에서만 사용합니다.")
    connection = (provider, api_key)
    if connection != st.session_state["llm_connection"]:
        st.session_state["llm_models"] = []
        st.session_state["llm_connection"] = None
        st.session_state.pop("llm_model", None)
        st.session_state.pop("llm_effort", None)
    if st.button("연결", key="connect_llm", disabled=not api_key and not configured):
        credentials = {"provider": provider}
        if api_key:
            credentials["api_key"] = api_key
        st.session_state["llm_models"] = []
        st.session_state["llm_connection"] = None
        with st.spinner("사용 가능한 모델을 확인하고 있습니다."):
            try:
                response = httpx.post(f"{api_url}/llm/models", json=credentials, timeout=timeout)
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                detail = exc.response.json()["detail"]
                st.error(detail["message"] if isinstance(detail, dict) else "API 키와 제공자를 확인해 주세요.")
            except httpx.RequestError:
                st.error("서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.")
            else:
                models = LLMModelsResponse.model_validate(response.json())
                st.session_state["llm_models"] = models.models
                st.session_state["llm_connection"] = connection
    if st.session_state["llm_models"]:
        model_labels = {item.id: item.label for item in st.session_state["llm_models"]}
        if st.session_state.get("llm_model") not in model_labels:
            st.session_state["llm_model"] = next(iter(model_labels))
        model_id = st.selectbox(
            "모델", list(model_labels), format_func=model_labels.__getitem__,
            key="llm_model", persist_state="session",
        )
        model = next(item for item in st.session_state["llm_models"] if item.id == model_id)
        efforts = model.reasoning_efforts if provider == "openai" else model.efforts
        if st.session_state.get("llm_effort") not in efforts:
            st.session_state["llm_effort"] = None
        effort = st.selectbox(
            "추론 수준", [None, *efforts], key="llm_effort", persist_state="session",
            format_func=lambda value: "자동 (모델 기본값)" if value is None else value,
            disabled=not efforts,
        )
        selection = {"provider": provider, "model": model_id}
        if api_key:
            selection["api_key"] = api_key
        if effort is not None:
            selection["reasoning_effort" if provider == "openai" else "effort"] = effort

with st.form("question_form"):
    question = st.text_area(
        "질문", placeholder="통신 설정에 필요한 파라미터를 알려줘.", height=120, key="question",
    )
    submitted = st.form_submit_button(
        "질문 보내기", key="submit_question", type="primary", disabled=selection is None,
    )

if submitted:
    with st.spinner("답변을 생성하고 있습니다."):
        try:
            response = httpx.post(
                f"{api_url}/questions",
                json={"question": question, "llm": selection},
                cookies=conversation_cookies,
                timeout=timeout,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            detail = exc.response.json()["detail"]
            if isinstance(detail, dict):
                st.error(detail["message"])
            else:
                st.error("질문을 확인해 주세요.")
        except httpx.RequestError:
            st.error("서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.")
        else:
            conversation_cookies.update(response.cookies)
            result = QuestionResponse.model_validate(response.json())
            if result.answer_mode == "general":
                st.caption("등록된 매뉴얼이 없어 일반 지식으로 생성한 답변입니다.")
            st.markdown(result.answer)
            for source in result.sources:
                location = []
                if source.page_number is not None:
                    location.append(f"{source.page_number}페이지")
                if source.section_path:
                    location.append(" > ".join(source.section_path))
                if source.line_start is not None:
                    location.append(f"{source.line_start}–{source.line_end}줄")
                with st.expander(" · ".join([source.title, *location])):
                    st.markdown(source.content)
