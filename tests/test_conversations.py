"""Offline contracts for owned sessions and stateless router requests."""

import re
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from typing import Any
from unittest import TestCase
from unittest.mock import patch

from core import var_specialist_agent as var
from core.var_specialist_agent import AssetClass

ROOT = Path(__file__).resolve().parents[1]


def user(question: str) -> dict[str, str]:
    return {"role": "user", "content": question}


class ConversationTests(TestCase):
    def setUp(self) -> None:
        self.config = var.AgentConfig(
            base_prompt_path=ROOT / "core/base_system_prompt.md",
            overlay_dir=ROOT / "asset_class",
        )
        self.requests: list[list[dict[str, str]]] = []
        self.prompts: list[str] = []
        self.enterContext(patch.object(var, "call_claude", self.record))

    def record(self, messages: list[dict[str, str]], system: str, **kwargs: object) -> str:
        self.requests.append(deepcopy(messages))
        self.prompts.append(system)
        return "synthetic answer"

    def test_router_keeps_interleaved_callers_separate(self) -> None:
        router = var.VarAgentRouter(self.config)
        router.ask("CDS caller A")
        router.ask("FX caller B")
        router.ask("CDS caller C")
        self.assertEqual(self.requests[-1], [user("CDS caller C")])
        self.assertEqual(router.last_route, AssetClass.CREDIT)

    def test_explicit_and_auto_routes_cannot_share_history(self) -> None:
        router = var.VarAgentRouter(self.config)
        router.ask("CDS caller A")
        router.ask_specific("FX caller B", AssetClass.CREDIT)
        router.ask_specific("caller C", AssetClass.CREDIT)
        self.assertEqual(self.requests[1:], [[user("FX caller B")], [user("caller C")]])
        self.assertEqual(self.prompts[0], self.prompts[1])

    def test_router_preserves_caller_configuration(self) -> None:
        router = var.VarAgentRouter(self.config)
        router.ask("CDS")
        router.ask("FX")
        self.assertEqual(self.config.asset_class, AssetClass.AUTO)

    def test_router_reset_clears_last_route(self) -> None:
        router = var.VarAgentRouter(self.config)
        router.ask("CDS")
        router.reset_all()
        self.assertIsNone(router.last_route)

    def test_router_only_reports_a_successfully_resolved_route(self) -> None:
        router = var.VarAgentRouter(self.config)
        router.ask_specific("NDF", AssetClass.AUTO)
        self.assertEqual(router.last_route, AssetClass.FX)
        with patch.object(var, "call_claude", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                router.ask("CDS")
        self.assertEqual(router.last_route, AssetClass.FX)

    def test_blank_questions_never_send_or_lock(self) -> None:
        agent = var.VarSpecialistAgent(config=self.config)
        with self.assertRaises(ValueError):
            agent.ask("  \n")
        self.assertIsNone(agent.active_asset_class)
        self.assertEqual(self.requests, [])

    def test_conversation_limit_requires_explicit_reset(self) -> None:
        agent = var.VarSpecialistAgent(config=replace(self.config, max_turns=1))
        agent.ask("NDF")
        with self.assertRaisesRegex(ValueError, "reset"):
            agent.ask("more")
        self.assertEqual(len(self.requests), 1)
        agent.reset()
        agent.ask("CDS")
        self.assertEqual(self.requests[-1], [user("CDS")])

    def test_invalid_limits_including_old_positional_temperature_fail_locally(self) -> None:
        # Exercise invalid dynamic inputs, including the old second positional parameter.
        make_config: Any = var.AgentConfig
        with self.assertRaisesRegex(ValueError, "integer"):
            make_config("model", 0.1)
        for field in ("max_tokens", "max_turns"):
            for value in (0, -1, 1.5, True):
                with self.subTest(field=field, value=value):
                    with self.assertRaisesRegex(ValueError, "integer"):
                        make_config(**{field: value})

    def test_configuration_selects_desk_unless_explicitly_overridden(self) -> None:
        config = replace(self.config, asset_class=AssetClass.RATES)
        rates = var.VarSpecialistAgent(config=config)
        credit = var.VarSpecialistAgent(AssetClass.CREDIT, config=config)
        self.assertEqual(rates.active_asset_class, AssetClass.RATES)
        self.assertEqual(credit.active_asset_class, AssetClass.CREDIT)
        self.assertEqual(config.asset_class, AssetClass.RATES)
        expected = var.compose_system_prompt(AssetClass.RATES, config)
        self.assertEqual(rates.get_system_prompt(), expected)

    def test_auto_inspection_returns_the_prompt_sent(self) -> None:
        agent = var.VarSpecialistAgent(config=self.config)
        agent.ask("crack spread VaR")
        self.assertEqual(agent.active_asset_class, AssetClass.COMMODITIES)
        self.assertEqual(agent.get_system_prompt(), self.prompts[-1])

    def test_same_question_keeps_each_desk_role_through_a_cross_market_follow_up(self) -> None:
        # Hold the questions constant so only the assigned specialist changes.
        for desk in AssetClass:
            if desk == AssetClass.AUTO:
                continue
            with self.subTest(desk=desk):
                agent = var.VarSpecialistAgent(desk, self.config)
                agent.ask("The book is hedged but still loses in stress. What do you check first?")
                agent.ask("What if FX and rates move together?")
                first, follow_up = self.prompts[-2:]
                self.assertEqual(first, follow_up)
                roles = re.findall(r"^You are an? ([\w-]+) VaR specialist\.", first, re.MULTILINE)
                self.assertEqual(
                    [role.casefold().removesuffix("-focused") for role in roles],
                    [desk.value.replace("_", "-")],
                )

    def test_auto_locks_desk_until_reset(self) -> None:
        agent = var.VarSpecialistAgent(config=self.config)
        agent.ask("crack spread VaR")
        agent.ask("CDS")
        self.assertEqual(agent.active_asset_class, AssetClass.COMMODITIES)
        self.assertEqual(self.prompts[0], self.prompts[1])
        agent.reset()
        self.assertIsNone(agent.active_asset_class)
        agent.ask("CDS")
        self.assertEqual(agent.active_asset_class, AssetClass.CREDIT)
        self.assertEqual(self.requests[-1], [user("CDS")])

    def test_fixed_reset_preserves_desk_and_clears_history(self) -> None:
        agent = var.VarSpecialistAgent(AssetClass.FX, config=self.config)
        agent.ask("NDF")
        agent.reset()
        agent.ask("CDS")
        self.assertEqual(agent.active_asset_class, AssetClass.FX)
        self.assertEqual(self.prompts[0], self.prompts[1])
        self.assertEqual(self.requests[-1], [user("CDS")])

    def test_failed_first_turn_does_not_choose_desk_or_replay_question(self) -> None:
        agent = var.VarSpecialistAgent(config=self.config)
        with patch.object(var, "call_claude", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                agent.ask("FX failed")
        self.assertIsNone(agent.active_asset_class)
        agent.ask("CDS retry")
        self.assertEqual(agent.active_asset_class, AssetClass.CREDIT)
        self.assertEqual(self.requests[-1], [user("CDS retry")])

    def test_failed_follow_up_keeps_only_complete_turns(self) -> None:
        agent = var.VarSpecialistAgent(config=self.config)
        answer = agent.ask("NDF")
        with patch.object(var, "call_claude", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                agent.ask("failed follow-up")
        agent.ask("retry")
        self.assertEqual(agent.active_asset_class, AssetClass.FX)
        self.assertEqual(
            self.requests[-1],
            [user("NDF"), {"role": "assistant", "content": answer}, user("retry")],
        )
