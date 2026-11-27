"""실제 키와 외부 호출 없이 제공자 연결과 질문별 모델 선택 화면을 검증한다."""

import os
from pathlib import Path
import unittest
from unittest.mock import patch

import httpx
from streamlit.proto.TextInput_pb2 import TextInput
from streamlit.testing.v1 import AppTest

with (
    patch("pydantic_settings.sources.DotEnvSettingsSource._read_env_files", return_value={}),
    patch.dict(os.environ, {"LLM_API_KEY": "sk-test-only"}),
):
    from app.core import config


class LLMSelectionUITests(unittest.TestCase):
    """제공자·키 변경 시 연결을 초기화하고 모델별 옵션만 질문에 전달하는지 확인한다."""

    def setUp(self) -> None:
        """가짜 제공자·모델 응답과 사용자별 Streamlit 실행 환경을 준비한다."""
        self.providers = {
            "providers": [
                {"provider": "openai", "label": "OpenAI", "configured": False},
                {"provider": "anthropic", "label": "Claude", "configured": True},
            ],
            "default_provider": "anthropic",
        }
        self.models = {
            "openai": [{
                "provider": "openai", "id": "offline-openai", "label": "Offline OpenAI",
                "reasoning_efforts": ["low", "medium"],
            }],
            "anthropic": [
                {
                    "provider": "anthropic", "id": "offline-claude", "label": "Offline Claude",
                    "efforts": ["low", "medium", "high"],
                },
                {
                    "provider": "anthropic", "id": "offline-basic", "label": "Offline basic",
                    "efforts": [],
                },
            ],
        }
        configuration = config.Settings(
            _env_file=None, server_url="http://ui.invalid:8123",
            llm_api_key=None, openai_api_key=None, anthropic_api_key=None,
        )
        configuration_patch = patch.object(config, "settings", configuration)
        configuration_patch.start()
        self.addCleanup(configuration_patch.stop)
        get_patch = patch("httpx.get", return_value=httpx.Response(
            200, json=self.providers, request=httpx.Request("GET", "http://ui.invalid/providers"),
        ))
        self.get = get_patch.start()
        self.addCleanup(get_patch.stop)
        post_patch = patch("httpx.post", side_effect=self.respond)
        self.post = post_patch.start()
        self.addCleanup(post_patch.stop)
        self.page = AppTest.from_file(
            str(Path(__file__).resolve().parents[1] / "ui/app.py"), default_timeout=10,
        ).run()
        self.page.switch_page("chat.py").run()
        self.assertFalse(self.page.exception)

    def respond(self, url: str, **kwargs: object) -> httpx.Response:
        """모델 조회와 답변 생성 요청에 외부 통신 없이 고정 응답을 반환한다."""
        payload = kwargs["json"]
        if url.endswith("/llm/models"):
            body = {"provider": payload["provider"], "models": self.models[payload["provider"]]}
        else:
            body = {"answer": "테스트 답변", "answer_mode": "general", "sources": []}
        return httpx.Response(200, json=body, request=httpx.Request("POST", url))

    def test_registered_provider_and_model_default_are_automatic(self) -> None:
        """등록된 키의 제공자를 처음 선택하고 연결 후 모델 기본 추론 수준을 사용한다."""
        self.assertEqual(self.page.segmented_control(key="llm_provider").value, "anthropic")
        self.assertEqual(self.page.text_input(key="llm_api_key").proto.type, TextInput.PASSWORD)
        self.assertTrue(self.page.button(key="submit_question").disabled)
        self.post.assert_not_called()
        self.page.button(key="connect_llm").click().run()
        self.assertFalse(self.page.exception)
        self.assertEqual(self.page.selectbox(key="llm_model").value, "offline-claude")
        self.assertIsNone(self.page.selectbox(key="llm_effort").value)
        self.page.text_area(key="question").set_value("설정을 설명해줘")
        self.page.button(key="submit_question").click().run()
        self.assertFalse(self.page.exception)
        self.assertEqual(self.post.call_args.kwargs["json"], {
            "question": "설정을 설명해줘",
            "llm": {"provider": "anthropic", "model": "offline-claude"},
        })
        self.assertEqual(self.get.call_count, 1)

    def test_entered_key_and_provider_option_reach_the_question(self) -> None:
        """비밀번호 입력 키와 Claude 전용 effort를 전달하고 화면 본문에는 키를 표시하지 않는다."""
        private_key = "sk-ant-offline-private"
        self.page.text_input(key="llm_api_key").set_value(private_key).run()
        self.page.button(key="connect_llm").click().run()
        self.assertEqual(self.post.call_args.kwargs["json"], {
            "provider": "anthropic", "api_key": private_key,
        })
        self.page.selectbox(key="llm_effort").select("high").run()
        self.page.text_area(key="question").set_value("질문")
        self.page.button(key="submit_question").click().run()
        self.assertFalse(self.page.exception)
        self.assertEqual(self.post.call_args.kwargs["json"]["llm"], {
            "provider": "anthropic", "model": "offline-claude", "api_key": private_key,
            "effort": "high",
        })
        for element in [*self.page.markdown, *self.page.caption, *self.page.error]:
            self.assertNotIn(private_key, element.value)

    def test_provider_change_clears_key_and_uses_openai_options(self) -> None:
        """제공자를 바꾸면 기존 키·모델을 해제하고 OpenAI 파라미터만 전달한다."""
        self.page.text_input(key="llm_api_key").set_value("sk-ant-offline").run()
        self.page.button(key="connect_llm").click().run()
        self.page.selectbox(key="llm_effort").select("high").run()
        self.page.segmented_control(key="llm_provider").set_value("openai").run()
        self.assertFalse(self.page.exception)
        self.assertEqual(self.page.text_input(key="llm_api_key").value, "")
        self.assertEqual(len(self.page.selectbox), 0)
        self.assertTrue(self.page.button(key="submit_question").disabled)
        self.page.text_input(key="llm_api_key").set_value("sk-openai-offline").run()
        self.page.button(key="connect_llm").click().run()
        self.page.selectbox(key="llm_effort").select("medium").run()
        self.page.text_area(key="question").set_value("다른 질문")
        self.page.button(key="submit_question").click().run()
        self.assertFalse(self.page.exception)
        self.assertEqual(self.post.call_args.kwargs["json"]["llm"], {
            "provider": "openai", "model": "offline-openai", "api_key": "sk-openai-offline",
            "reasoning_effort": "medium",
        })

    def test_changed_key_requires_a_new_connection(self) -> None:
        """키를 바꾼 직후 기존 모델 연결로 질문을 보내지 못하게 한다."""
        self.page.button(key="connect_llm").click().run()
        self.assertFalse(self.page.button(key="submit_question").disabled)
        self.page.text_input(key="llm_api_key").set_value("sk-ant-changed").run()
        self.assertFalse(self.page.exception)
        self.assertTrue(self.page.button(key="submit_question").disabled)
        self.assertEqual(len(self.page.selectbox), 0)

    def test_unsupported_effort_resets_to_automatic(self) -> None:
        """추론 수준을 지원하지 않는 모델에는 이전 모델의 effort를 보내지 않는다."""
        self.page.button(key="connect_llm").click().run()
        self.page.selectbox(key="llm_effort").select("high").run()
        self.page.selectbox(key="llm_model").select("offline-basic").run()
        self.assertFalse(self.page.exception)
        self.assertTrue(self.page.selectbox(key="llm_effort").disabled)
        self.assertIsNone(self.page.selectbox(key="llm_effort").value)
        self.page.text_area(key="question").set_value("기본 모델 질문")
        self.page.button(key="submit_question").click().run()
        self.assertNotIn("effort", self.post.call_args.kwargs["json"]["llm"])

    def test_connection_error_disables_questions(self) -> None:
        """모델 조회 실패를 명시하고 이전 연결을 이용해 질문하지 못하게 한다."""
        self.page.button(key="connect_llm").click().run()
        self.post.side_effect = None
        self.post.return_value = httpx.Response(
            502, json={"detail": {"code": "llm_failed", "message": "모델 조회에 실패했습니다."}},
            request=httpx.Request("POST", "http://ui.invalid/llm/models"),
        )
        self.page.button(key="connect_llm").click().run()
        self.assertFalse(self.page.exception)
        self.assertEqual(self.page.error[0].value, "모델 조회에 실패했습니다.")
        self.assertTrue(self.page.button(key="submit_question").disabled)

    def test_invalid_registered_key_can_be_replaced_in_the_ui(self) -> None:
        """기존 키의 제공자를 판별하지 못해도 새 키로 연결할 수 있게 한다."""
        self.providers["default_provider"] = None
        self.providers["configuration_error"] = "기존 키의 제공자를 선택하고 키를 입력해 주세요."
        for provider in self.providers["providers"]:
            provider["configured"] = False
        self.get.return_value = httpx.Response(
            200, json=self.providers, request=httpx.Request("GET", "http://ui.invalid/providers"),
        )
        del self.page.session_state["llm_providers"]
        self.page.run()
        self.assertFalse(self.page.exception)
        self.assertEqual(self.page.warning[0].value, self.providers["configuration_error"])
        self.page.text_input(key="llm_api_key").set_value("sk-ant-ui-replacement").run()
        self.page.button(key="connect_llm").click().run()
        self.assertFalse(self.page.exception)
        self.assertFalse(self.page.button(key="submit_question").disabled)


if __name__ == "__main__":
    unittest.main()
