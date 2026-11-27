"""채팅과 매뉴얼 등록 화면으로 이동하는 홈 화면을 표시한다."""

import streamlit as st

from app.core.config import PROJECT_ROOT

st.title("매뉴얼 도우미")
st.write("질문하거나 Markdown 매뉴얼을 등록하세요.")
st.page_link(PROJECT_ROOT / "ui/chat.py", label="채팅", icon=":material/chat:")
st.caption("매뉴얼을 바탕으로 답변하며, 등록된 매뉴얼이 없으면 일반 지식으로 답변합니다.")
st.page_link(PROJECT_ROOT / "ui/manuals.py", label="매뉴얼 등록", icon=":material/upload_file:")
st.caption("MD 파일만 업로드하면 검색에 사용할 수 있도록 등록합니다.")
