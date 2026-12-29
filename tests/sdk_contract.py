"""Run separately with the chat extra. Use real SDK encoding and decoding, no HTTP."""

import json
import os
from typing import Any
from unittest import TestCase
from unittest.mock import patch

import anthropic
import httpx2

from core import var_specialist_agent as var


class SDKContractTests(TestCase):
    def setUp(self) -> None:
        self.enterContext(patch.dict(os.environ, {"ANTHROPIC_API_KEY": self.id()}, clear=True))
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("No network")))
        self.status = 200
        self.requests: list[dict] = []
        constructor = anthropic.Anthropic

        def offline_client(**kwargs: Any) -> anthropic.Anthropic:
            transport = httpx2.MockTransport(self.handle)
            return constructor(**kwargs, http_client=httpx2.Client(transport=transport))

        self.enterContext(patch.object(anthropic, "Anthropic", side_effect=offline_client))

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(json.loads(request.content))
        if self.status == 408:
            raise httpx2.ReadTimeout("sensitive detail", request=request)
        if self.status != 200:
            return httpx2.Response(
                self.status, json={"type": "error", "error": {"message": "sensitive detail"}}
            )
        return httpx2.Response(
            200,
            json={
                "type": "message",
                "role": "assistant",
                "model": self.requests[-1]["model"],
                "id": "msg_test",
                "content": [{"type": "text", "text": "offline answer"}],
                "stop_reason": "end_turn",
                "usage": {"input_tokens": 1, "output_tokens": 2},
            },
        )

    def test_real_sdk_serialises_only_the_selected_prompt_and_question(self) -> None:
        config = var.AgentConfig(model="test-model", max_tokens=123)
        session = var.VarSpecialistAgent(config=config)
        self.assertEqual(session.ask("DV01"), "offline answer")
        self.assertEqual(
            self.requests,
            [
                {
                    "system": session.get_system_prompt(),
                    "model": config.model,
                    "max_tokens": config.max_tokens,
                    "messages": [{"role": "user", "content": "DV01"}],
                }
            ],
        )

    def test_question_only_baseline_omits_system_instructions(self) -> None:
        messages = [{"role": "user", "content": "synthetic question"}]
        var.call_claude(messages=messages, system="")
        self.assertEqual(self.requests[0]["messages"], messages)
        self.assertNotIn("system", self.requests[0])

    def test_authentication(self) -> None:
        self.check_failure(401, "ANTHROPIC_API_KEY")

    def test_not_found(self) -> None:
        self.check_failure(404, "model")

    def test_throttled(self) -> None:
        self.check_failure(429, "rate limit")

    def test_timeout(self) -> None:
        self.check_failure(408, "timed out")

    def test_server_error(self) -> None:
        self.check_failure(500, "500")

    def check_failure(self, status: int, message: str) -> None:
        self.status = status
        agent = var.VarSpecialistAgent()
        with self.assertRaisesRegex(RuntimeError, message) as failure:
            agent.ask("FX sensitive detail")
        self.assertNotIn("sensitive detail", str(failure.exception))
        self.assertIsNone(agent.active_asset_class)
        self.assertEqual(agent.conversation, [])
