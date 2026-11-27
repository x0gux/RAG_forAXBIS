"""Markdown 파일만 업로드하여 매뉴얼 등록 결과를 표시한다."""

from math import ceil
from urllib.parse import urlsplit

import httpx
import streamlit as st

from app.core.config import settings
from app.schemas import ManualCreateResponse

st.title("매뉴얼 등록")
uploaded = st.file_uploader(
    "Markdown 파일", type=["md"], key="manual_file",
    max_upload_size=ceil(settings.manual_max_upload_bytes / 1024**2),
    help=f"최대 {settings.manual_max_upload_bytes:,}바이트의 UTF-8 파일을 등록할 수 있습니다.",
)
submitted = st.button("매뉴얼 등록", key="submit_manual", type="primary", disabled=uploaded is None)

if submitted:
    page_url = urlsplit(st.context.url or str(settings.server_url))
    api_url = f"{page_url.scheme}://{page_url.netloc}{settings.api_prefix}/manuals"
    with st.spinner("매뉴얼을 등록하고 있습니다."):
        try:
            response = httpx.post(
                api_url,
                files={"file": (uploaded.name, uploaded.getvalue(), "text/markdown")},
                timeout=httpx.Timeout(settings.http_timeout, connect=settings.http_connect_timeout),
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            detail = exc.response.json()["detail"]
            if isinstance(detail, dict):
                st.error(detail["message"])
            else:
                st.error("Markdown 파일을 확인해 주세요.")
        except httpx.RequestError:
            st.error("서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.")
        else:
            result = ManualCreateResponse.model_validate(response.json())
            st.success("매뉴얼 등록이 완료되었습니다.")
            st.caption(f"검색 근거 {result.chunk_count}개를 등록했습니다.")
