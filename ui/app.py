"""홈·채팅·매뉴얼 등록 화면의 탐색 메뉴를 구성한다."""

import streamlit as st

from app.core.config import PROJECT_ROOT

st.set_page_config(page_title="매뉴얼 도우미", page_icon=":material/menu_book:", layout="centered")
page = st.navigation(
    [
        st.Page(PROJECT_ROOT / "ui/home.py", title="홈", icon=":material/home:", default=True),
        st.Page(PROJECT_ROOT / "ui/chat.py", title="채팅", icon=":material/chat:", url_path="chat"),
        st.Page(
            PROJECT_ROOT / "ui/manuals.py", title="매뉴얼 등록",
            icon=":material/upload_file:", url_path="manuals",
        ),
    ],
    position="top",
)
page.run()
