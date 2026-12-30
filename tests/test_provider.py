"""Exercise responses and errors without importing the optional SDK."""

import os
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

from core import var_specialist_agent as var
from core.provider import ProviderError


class ProviderTests(TestCase):
    def setUp(self) -> None:
        self.enterContext(patch.dict(os.environ, {"ANTHROPIC_API_KEY": self.id()}))
        self.client = MagicMock()
        self.client.__enter__.return_value = self.client
        self.create = self.client.messages.create
        self.sdk = SimpleNamespace(Anthropic=MagicMock(return_value=self.client))
        self.enterContext(patch.dict(sys.modules, {"anthropic": self.sdk}))

    def ask(self) -> str:
        return var.VarSpecialistAgent(var.AssetClass.RATES).ask("DV01")

    def test_collects_text_blocks_and_omits_unsupported_sampling_options(self) -> None:
        self.create.return_value = SimpleNamespace(
            stop_reason="end_turn",
            content=[
                SimpleNamespace(type="thinking", thinking="private"),
                SimpleNamespace(type="text", text="Result"),
                SimpleNamespace(type="text", text="Assumptions"),
            ],
        )
        self.assertEqual(self.ask().split(), ["Result", "Assumptions"])
        args = self.create.call_args.kwargs
        self.assertNotIn("temperature", args)
        self.assertEqual(args["model"], "claude-sonnet-5-6")
        self.assertEqual(args["messages"], [{"role": "user", "content": "DV01"}])

    def test_no_credentials_no_request(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "ANTHROPIC_API_KEY"):
                self.ask()
        self.sdk.Anthropic.assert_not_called()

    def test_unrecognised_stop_reasons_are_not_echoed(self) -> None:
        self.create.return_value = SimpleNamespace(stop_reason="sensitive detail", content=[])
        with self.assertRaises(ProviderError) as failure:
            self.ask()
        self.assertNotIn("sensitive detail", str(failure.exception))

    def test_missing_optional_dependency(self) -> None:
        with patch.dict(sys.modules, {"anthropic": None}):
            with self.assertRaisesRegex(RuntimeError, r"install '\.\[chat\]'"):
                self.ask()

    def test_missing_fields_do_not_escape_as_internal_errors_or_commit_a_turn(self) -> None:
        session = var.VarSpecialistAgent()
        for reply in (
            SimpleNamespace(content=[]),
            SimpleNamespace(stop_reason="end_turn", content=None),
            SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text")]),
        ):
            with self.subTest(reply=reply):
                self.create.return_value = reply
                with self.assertRaises(ProviderError):
                    session.ask("DV01")
                self.assertEqual(session.conversation, [])
                self.assertIsNone(session.active_asset_class)

    def test_partial_refused_and_empty_replies_are_never_answers(self) -> None:
        agent = var.VarSpecialistAgent()
        for reason, content, expected in (
            ("max_tokens", ["unsafe partial answer"], "max_tokens"),
            ("model_context_window_exceeded", ["part"], "context"),
            ("refusal", [], "refus"),
            ("tool_use", ["part"], "tool_use"),
            ("end_turn", [], "text"),
            ("end_turn", ["  "], "text"),
        ):
            with self.subTest(reason=reason, content=content):
                self.create.return_value = SimpleNamespace(
                    stop_reason=reason,
                    content=[SimpleNamespace(type="text", text=t) for t in content],
                )
                with self.assertRaisesRegex(RuntimeError, expected):
                    agent.ask("DV01")
                self.assertEqual(agent.conversation, [])
                self.assertIsNone(agent.active_asset_class)
