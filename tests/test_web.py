"""임시 서버에서 통합 UI의 HTTP·WebSocket·API 연결을 검증한다."""

import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urljoin, urlsplit, urlunsplit
from unittest.mock import patch

import httpx
from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.Element_pb2 import Element
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg
from streamlit.proto.TextInput_pb2 import TextInput
from streamlit.testing.v1 import AppTest
from websockets.sync.client import ClientConnection, connect

QUESTION_ERROR_CASES = (
    ("search-service-error", "SearchServiceError", 503, "검색 서비스 테스트 오류"),
    ("llm-service-error", "LLMServiceError", 502, "AI 응답 테스트 오류"),
    ("llm-configuration-error", "LLMConfigurationError", 503, "AI 설정 테스트 오류"),
    ("input-too-large-error", "RAGInputTooLargeError", 422, "질문 토큰 한도 테스트 오류"),
)
QUESTION_SOURCE = {
    "manual_id": "00000000-0000-0000-0000-000000000001",
    "chunk_id": "00000000-0000-0000-0000-000000000002",
    "chunk_index": None,
    "title": "테스트 매뉴얼",
    "page_number": None, "section_path": ["통신 설정"], "line_start": 3, "line_end": 7,
    "content": "Set communication baud rate using parameter P100.",
    "metadata": {"manufacturers": [], "robot_models": [], "manual_versions": []},
}
MANUAL_ID = "00000000-0000-0000-0000-000000000001"


class IntegratedWebTests(unittest.TestCase):
    """같은 서버에서 UI 자원과 실제 입력·응답이 동작하는지 확인한다."""

    @classmethod
    def setUpClass(cls) -> None:
        """비밀 설정과 등록·검색·AI 호출을 격리한 임시 Uvicorn 서버를 실행한다."""
        cls.project_root = Path(__file__).resolve().parents[1]
        configuration = json.loads(
            (cls.project_root / "config/settings.json").read_text(encoding="utf-8")
        )
        configuration.update({
            "main_path": "/",
            "api_prefix": "/test-api",
            "docs_path": "/test-docs",
            "health_path": "/test-health",
            "server_reload": False,
            "manual_max_upload_bytes": 4096,
        })
        cls.upload_limit = configuration["manual_max_upload_bytes"]
        server_url = urlsplit(configuration["server_url"])
        cls.main_path = configuration["main_path"]
        cls.api_prefix = configuration["api_prefix"]
        cls.docs_path = configuration["docs_path"]
        cls.health_path = configuration["health_path"]
        with socket.socket() as reservation:
            reservation.bind((server_url.hostname, 0))
            port = reservation.getsockname()[1]
        host = server_url.hostname
        authority = f"[{host}]" if ":" in host else host
        cls.base_url = urlunsplit((server_url.scheme, f"{authority}:{port}", "", "", ""))
        cls.main_url = cls.base_url + cls.main_path
        configuration["server_url"] = cls.base_url
        cls.configuration_directory = tempfile.TemporaryDirectory(prefix="llmrag-web-config-")
        configuration_path = Path(cls.configuration_directory.name) / "settings.json"
        configuration_path.write_text(json.dumps(configuration), encoding="utf-8")
        environment = os.environ.copy()
        for name in (
            "DATABASE_URL", "DATABASE_PASSWORD", "POSTGRES_ADMIN_PASSWORD",
            "QDRANT_URL", "QDRANT_API_KEY", "LLM_PROVIDER",
            "LLM_MODEL", "LLM_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY",
        ):
            environment.pop(name, None)
        environment["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
        environment["STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION"] = "true"
        bootstrap = (
            "from unittest.mock import Mock, patch\n"
            "from uuid import uuid4\n"
            "with patch('pydantic_settings.sources.DotEnvSettingsSource._read_env_files', return_value={}):\n"
            "    from app.core import config\n"
            f"    config.Settings.model_config['json_file'] = {str(configuration_path)!r}\n"
            "    config.settings = config.Settings(_env_file=None)\n"
            "    from app.main import app\n"
            "from app import services\n"
            "from app.schemas import QuestionRequest, QuestionResponse, ManualCreateRequest, ManualCreateResponse\n"
            "from app.services import conversations, llm, manuals, rag\n"
            "llm.get_providers = Mock(return_value={\n"
            "    'providers': [\n"
            "        {'provider': 'openai', 'label': 'OpenAI', 'configured': True},\n"
            "        {'provider': 'anthropic', 'label': 'Claude', 'configured': False},\n"
            "    ], 'default_provider': 'openai',\n"
            "})\n"
            "llm.list_models = Mock(return_value={\n"
            "    'provider': 'openai', 'models': [\n"
            "        {'provider': 'openai', 'id': 'offline-web-model', 'label': 'Offline web model',\n"
            "         'reasoning_efforts': ['low', 'medium']},\n"
            "    ],\n"
            "})\n"
            "llm.resolve_selection = Mock(side_effect=lambda selection: selection)\n"
            f"error_cases = {QUESTION_ERROR_CASES!r}\n"
            "errors = {question: getattr(services, name)(message) for question, name, _, message in error_cases}\n"
            "def answer_question(payload: QuestionRequest) -> QuestionResponse:\n"
            "    \"\"\"외부 호출 없이 고정 답변이나 질문별 서비스 오류를 반환한다.\"\"\"\n"
            "    assert set(payload.model_dump()) == {'question', 'llm'}\n"
            "    if payload.question in errors:\n"
            "        raise errors[payload.question]\n"
            "    if payload.question == 'general-question':\n"
            "        result = QuestionResponse(answer='일반 지식 테스트 답변', sources=[], answer_mode='general')\n"
            "    else:\n"
            f"        result = QuestionResponse(answer='자동 검색 테스트 답변', sources=[{QUESTION_SOURCE!r}], answer_mode='manual')\n"
            "    return result\n"
            "rag.answer_question = Mock(side_effect=answer_question)\n"
            "def answer_in_conversation(payload: QuestionRequest, session_id):\n"
            "    \"\"\"DB 없이 쿠키 전달을 확인하고 기존 질문 응답 모의를 호출한다.\"\"\"\n"
            "    if payload.question == 'session-followup':\n"
            "        assert session_id is not None\n"
            "    return rag.answer_question(payload), session_id or uuid4()\n"
            "conversations.answer_in_conversation = Mock(side_effect=answer_in_conversation)\n"
            "def register_manual(payload: ManualCreateRequest) -> ManualCreateResponse:\n"
            "    \"\"\"실제 저장 없이 전달된 Markdown 파일과 필수 정보를 확인한다.\"\"\"\n"
            "    assert payload.filename == 'manual.md'\n"
            "    assert payload.title == 'manual'\n"
            "    assert set(payload.model_dump()) == {'title', 'filename', 'markdown'}\n"
            "    assert payload.markdown.startswith('#')\n"
            "    return ManualCreateResponse(\n"
            f"        manual_id={MANUAL_ID!r}, page_count=0, chunk_count=2,\n"
            f"        source_path={MANUAL_ID!r} + '/source.md',\n"
            f"        jsonl_path={MANUAL_ID!r} + '/chunks.jsonl',\n"
            "    )\n"
            "manuals.register_manual = Mock(side_effect=register_manual)\n"
            "import uvicorn\n"
            f"uvicorn.run(app, host={host!r}, port={port}, log_level='warning')\n"
        )
        cls.log = tempfile.TemporaryFile()
        cls.process = subprocess.Popen(
            [sys.executable, "-X", "utf8", "-c", bootstrap],
            cwd=cls.project_root,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=cls.log,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        deadline = time.monotonic() + 30
        ready = False
        while not ready and time.monotonic() < deadline and cls.process.poll() is None:
            try:
                response = httpx.get(cls.base_url + cls.health_path, timeout=1)
                ready = response.status_code == 200
            except httpx.RequestError:
                time.sleep(0.1)
        if not ready:
            cls.log.seek(0)
            output = cls.log.read().decode("utf-8", errors="replace")
            cls.tearDownClass()
            raise RuntimeError(f"임시 서버를 실행하지 못했습니다.\n{output}")

    @classmethod
    def tearDownClass(cls) -> None:
        """테스트가 실행한 서버와 하위 프로세스만 정리한다."""
        if cls.process.poll() is None:
            subprocess.run(
                ["taskkill.exe", "/PID", str(cls.process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        cls.process.wait(timeout=10)
        cls.log.close()
        cls.configuration_directory.cleanup()

    def receive_run(self, websocket: ClientConnection, request: BackMsg) -> list[Element]:
        """채팅 페이지의 한 번 실행에서 오류 없이 완료된 화면 요소와 출처 제목을 수집한다."""
        request.rerun_script.page_name = "chat"
        request.rerun_script.context_info.url = self.main_url + "chat"
        websocket.send(request.SerializeToString())
        elements = []
        self.expander_labels = []
        finished = False
        deadline = time.monotonic() + 20
        while not finished:
            self.assertLess(time.monotonic(), deadline, "UI 실행이 완료되지 않았습니다.")
            message = ForwardMsg.FromString(websocket.recv(timeout=10))
            message_type = message.WhichOneof("type")
            if message_type == "delta" and message.delta.HasField("new_element"):
                element = message.delta.new_element
                self.assertNotEqual(element.WhichOneof("type"), "exception", element)
                elements.append(element)
            elif message_type == "delta" and message.delta.HasField("add_block"):
                block = message.delta.add_block
                if block.HasField("expandable"):
                    self.expander_labels.append(block.expandable.label)
            elif message_type == "script_finished":
                self.assertEqual(message.script_finished, ForwardMsg.FINISHED_SUCCESSFULLY)
                finished = True
        return elements

    def test_http_ui_assets_and_api(self) -> None:
        """파일 전용 등록 계약과 메타데이터를 포함한 API·출처 응답을 확인한다."""
        with httpx.Client(base_url=self.base_url, timeout=5) as client:
            page = client.get(self.main_path, follow_redirects=False)
            self.assertEqual(page.status_code, 200)
            self.assertIn("text/html", page.headers["content-type"])
            script_path = re.search(r'<script[^>]+src="([^"]+)"', page.text)
            self.assertIsNotNone(script_path)
            asset = client.get(urljoin(self.main_url, script_path.group(1)))
            self.assertEqual(asset.status_code, 200)
            self.assertIn("javascript", asset.headers["content-type"])
            for route in (
                self.health_path, self.docs_path, "/openapi.json",
                self.main_path + "_stcore/health",
                self.main_path + "chat", self.main_path + "manuals",
            ):
                with self.subTest(route=route):
                    self.assertEqual(client.get(route).status_code, 200)
            schema = client.get("/openapi.json").json()
            self.assertNotIn(self.api_prefix + "/chat", schema["paths"])
            self.assertIn(self.api_prefix + "/questions", schema["paths"])
            self.assertEqual(
                set(schema["components"]["schemas"]["QuestionRequest"]["properties"]),
                {"question", "llm"},
            )
            manual_route = self.api_prefix + "/manuals"
            body_schema = schema["paths"][manual_route]["post"]["requestBody"]["content"]["multipart/form-data"]["schema"]
            upload_schema = schema["components"]["schemas"][body_schema["$ref"].rsplit("/", 1)[-1]]
            self.assertEqual(set(upload_schema["properties"]), {"file"})
            self.assertEqual(upload_schema["required"], ["file"])
            file_bytes = (self.project_root / "examples/manual.md").read_bytes()
            response = client.post(
                manual_route,
                files={"file": ("manual.md", file_bytes, "text/markdown")},
            )
            self.assertEqual(response.status_code, 201, response.text)
            self.assertEqual(response.json()["chunk_count"], 2)
            self.assertEqual(response.json()["source_path"], MANUAL_ID + "/source.md")
            self.assertEqual(response.json()["jsonl_path"], MANUAL_ID + "/chunks.jsonl")
            self.assertEqual(response.json()["metadata"], {
                "manufacturers": [], "robot_models": [], "manual_versions": [],
            })
            self.assertEqual(client.post(manual_route, json={}).status_code, 422)
            self.assertEqual(client.post(
                manual_route,
                files={"file": ("manual.pdf", file_bytes, "application/pdf")},
            ).status_code, 422)
            payload = json.loads(
                (self.project_root / "examples/question.json").read_text(encoding="utf-8")
            )
            question_route = self.api_prefix + "/questions"
            response = client.post(question_route, json=payload)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["answer"], "자동 검색 테스트 답변")
            self.assertEqual(response.json()["sources"], [QUESTION_SOURCE])
            self.assertEqual(response.json()["answer_mode"], "manual")
            response = client.post(question_route, json={"question": "general-question"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {
                "answer": "일반 지식 테스트 답변", "sources": [], "answer_mode": "general",
            })
            self.assertEqual(set(payload), {"question", "llm"})
            self.assertEqual(client.post(question_route, json={}).status_code, 422)
            self.assertEqual(client.post(question_route, json={"question": "   "}).status_code, 422)
            for field, value in (
                ("manufacturer", "Test maker"), ("equipment_model", "M100"),
                ("search_mode", "auto"), ("top_k", 5),
            ):
                with self.subTest(removed_field=field):
                    self.assertEqual(client.post(question_route, json={
                        **payload, field: value,
                    }).status_code, 422)
            for question, _, expected_status, message in QUESTION_ERROR_CASES:
                with self.subTest(question=question):
                    response = client.post(question_route, json={"question": question})
                    self.assertEqual(response.status_code, expected_status)
                    self.assertEqual(response.json()["detail"]["message"], message)

    def test_markdown_upload_rejects_invalid_input_and_oversized_file(self) -> None:
        """파일만 받는 등록에서 잘못된 인코딩·빈 원문과 크기 한도를 저장 전에 거부한다."""
        cases = (
            ("invalid-utf8", b"\xff\xfe\x00"),
            ("empty-file", b""),
            ("whitespace-only", b" \r\n\t  "),
        )
        with httpx.Client(base_url=self.base_url, timeout=5) as client:
            for name, content in cases:
                with self.subTest(case=name):
                    response = client.post(
                        self.api_prefix + "/manuals",
                        files={"file": ("manual.md", content, "text/markdown")},
                    )
                    self.assertEqual(response.status_code, 422, response.text)
            response = client.post(
                self.api_prefix + "/manuals",
                files={"file": ("manual.md", b"#" + b"x" * self.upload_limit, "text/markdown")},
            )
            self.assertEqual(response.status_code, 413, response.text)
            self.assertEqual(response.json()["detail"]["code"], "upload_too_large")
            self.assertIn("업로드 크기 한도", response.json()["detail"]["message"])

    def test_home_navigation_and_file_only_registration(self) -> None:
        """홈에서 각 화면을 열고 추가 입력 없이 MD 파일 등록과 오류 표시를 확인한다."""
        with (
            patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
            patch.dict(os.environ, {
                "DATABASE_PASSWORD": "test-database-key",
                "POSTGRES_ADMIN_PASSWORD": "test-admin-key",
                "QDRANT_API_KEY": "test-vector-key",
                "LLM_API_KEY": "test-model-key",
            }),
        ):
            from app.core import config

            configuration = config.Settings(
                _env_file=None, server_url=self.base_url, api_prefix=self.api_prefix,
                manual_max_upload_bytes=self.upload_limit,
            )

        with patch.object(config, "settings", configuration):
            page = AppTest.from_file(str(self.project_root / "ui/app.py"), default_timeout=10).run()
            self.assertFalse(page.exception)
            self.assertEqual(page.title[0].value, "매뉴얼 도우미")
            self.assertEqual({link.value for link in page.page_link}, {"채팅", "매뉴얼 등록"})
            self.assertEqual(len(page.text_area), 0)
            self.assertEqual(len(page.file_uploader), 0)

            page.switch_page("chat.py").run()
            self.assertFalse(page.exception)
            self.assertEqual(page.title[0].value, "채팅")
            self.assertEqual(len(page.text_area), 1)
            self.assertEqual(len(page.file_uploader), 0)

            page.switch_page("manuals.py").run()
            self.assertFalse(page.exception)
            self.assertEqual(page.title[0].value, "매뉴얼 등록")
            self.assertEqual(len(page.file_uploader), 1)
            self.assertTrue(page.button(key="submit_manual").disabled)
            for widget_type in ("text_input", "text_area", "selectbox", "number_input"):
                with self.subTest(removed_metadata_widget=widget_type):
                    self.assertEqual(len(page.get(widget_type)), 0)

            file_bytes = (self.project_root / "examples/manual.md").read_bytes()
            page.file_uploader(key="manual_file").upload("manual.md", file_bytes, "text/markdown").run()
            self.assertFalse(page.exception)
            self.assertFalse(page.button(key="submit_manual").disabled)
            page.button(key="submit_manual").click().run()
            self.assertFalse(page.exception)
            self.assertEqual(page.success[0].value, "매뉴얼 등록이 완료되었습니다.")
            self.assertTrue(any(item.value == "검색 근거 2개를 등록했습니다." for item in page.caption))

            page.file_uploader(key="manual_file").upload("manual.md", b"\xff\xfe\x00", "text/markdown").run()
            page.button(key="submit_manual").click().run()
            self.assertFalse(page.exception)
            self.assertTrue(page.error)
            self.assertIn("UTF-8", page.error[0].value)

            oversized = b"#" + b"x" * self.upload_limit
            page.file_uploader(key="manual_file").upload("manual.md", oversized, "text/markdown").run()
            page.button(key="submit_manual").click().run()
            self.assertFalse(page.exception)
            self.assertTrue(page.error)
            self.assertIn("업로드 크기 한도", page.error[0].value)

    def test_websocket_ui_to_api(self) -> None:
        """AI 연결 이후 질문·출처·오류와 화면 재실행 사이의 대화 쿠키 유지를 확인한다."""
        server_url = urlsplit(self.base_url)
        websocket_url = server_url._replace(
            scheme="wss" if server_url.scheme == "https" else "ws",
            path=self.main_path + "_stcore/stream",
        ).geturl()
        with connect(
            websocket_url,
            origin=self.base_url,
            subprotocols=["streamlit"],
            max_size=None,
        ) as websocket:
            elements = self.receive_run(websocket, BackMsg())
            self.assertTrue(any(
                item.HasField("heading") and item.heading.body == "채팅"
                for item in elements
            ))
            for removed_widget in (
                "number_input", "selectbox", "file_uploader", "download_button", "json",
            ):
                with self.subTest(removed_widget=removed_widget):
                    self.assertFalse(any(item.HasField(removed_widget) for item in elements))
            buttons = {
                item.button.id.rsplit("-", 1)[-1]: item.button.id
                for item in elements if item.HasField("button")
            }
            self.assertEqual(set(buttons), {"connect_llm", "submit_question"})
            password = next(item.text_input for item in elements if item.HasField("text_input"))
            self.assertEqual(password.type, TextInput.PASSWORD)
            self.assertTrue(next(
                item.button.disabled for item in elements
                if item.HasField("button") and item.button.id == buttons["submit_question"]
            ))
            connection = BackMsg()
            connection.rerun_script.widget_states.widgets.add(
                id=buttons["connect_llm"], trigger_value=True,
            )
            elements = self.receive_run(websocket, connection)
            self.assertEqual(sum(item.HasField("selectbox") for item in elements), 2)
            self.assertFalse(next(
                item.button.disabled for item in elements
                if item.HasField("button") and item.button.id == buttons["submit_question"]
            ))
            self.assertEqual(sum(item.HasField("text_area") for item in elements), 1)
            question = next(
                item.text_area.id for item in elements
                if item.HasField("text_area") and item.text_area.id.endswith("-question")
            )
            submit = BackMsg()
            submit.rerun_script.widget_states.widgets.add(id=question, string_value="Explain communication settings.")
            submit.rerun_script.widget_states.widgets.add(id=buttons["submit_question"], trigger_value=True)
            elements = self.receive_run(websocket, submit)
            self.assertTrue(any(
                item.HasField("markdown") and item.markdown.body == "자동 검색 테스트 답변"
                for item in elements
            ))
            self.assertIn("테스트 매뉴얼 · 통신 설정 · 3–7줄", self.expander_labels)
            self.assertFalse(any("응답 상세" in label for label in self.expander_labels))
            self.assertFalse(any(item.HasField("json") for item in elements))
            followup = BackMsg()
            followup.rerun_script.widget_states.widgets.add(id=question, string_value="session-followup")
            followup.rerun_script.widget_states.widgets.add(id=buttons["submit_question"], trigger_value=True)
            elements = self.receive_run(websocket, followup)
            self.assertTrue(any(
                item.HasField("markdown") and item.markdown.body == "자동 검색 테스트 답변"
                for item in elements
            ))
            general = BackMsg()
            general.rerun_script.widget_states.widgets.add(id=question, string_value="general-question")
            general.rerun_script.widget_states.widgets.add(id=buttons["submit_question"], trigger_value=True)
            elements = self.receive_run(websocket, general)
            self.assertTrue(any(
                item.HasField("markdown") and item.markdown.body == "일반 지식 테스트 답변"
                for item in elements
            ))
            self.assertTrue(any(
                item.HasField("markdown") and item.markdown.body == "등록된 매뉴얼이 없어 일반 지식으로 생성한 답변입니다."
                for item in elements
            ))
            self.assertEqual(self.expander_labels, [])
            invalid = BackMsg()
            invalid.rerun_script.widget_states.widgets.add(id=question, string_value="   ")
            invalid.rerun_script.widget_states.widgets.add(id=buttons["submit_question"], trigger_value=True)
            elements = self.receive_run(websocket, invalid)
            self.assertTrue(any(
                item.HasField("alert") and item.alert.body == "질문을 확인해 주세요."
                for item in elements
            ))
            for error_question, _, _, message in QUESTION_ERROR_CASES:
                with self.subTest(question=error_question):
                    submit = BackMsg()
                    submit.rerun_script.widget_states.widgets.add(id=question, string_value=error_question)
                    submit.rerun_script.widget_states.widgets.add(id=buttons["submit_question"], trigger_value=True)
                    elements = self.receive_run(websocket, submit)
                    self.assertTrue(any(
                        item.HasField("alert") and item.alert.body == message
                        for item in elements
                    ))


if __name__ == "__main__":
    unittest.main()
