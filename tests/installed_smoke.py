"""Run with python -I after installing a wheel, editable checkout or source archive."""

import subprocess
import sys
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

import var_specialists as var
from var_specialists import var_specialist_agent as implementation


class InstalledTests(TestCase):
    def test_every_overlay_is_present_and_identical_to_its_source(self) -> None:
        root = Path(__file__).resolve().parents[1]
        base = (root / "core/base_system_prompt.md").read_text(encoding="utf-8")
        for desk in var.AssetClass:
            if desk != var.AssetClass.AUTO:
                with self.subTest(desk=desk):
                    source = root / "asset_class" / f"{desk.value}_var_specialist.md"
                    self.assertEqual(
                        var.VarSpecialistAgent(desk).get_system_prompt(),
                        base + "\n\n" + "=" * 80 + "\n\n" + source.read_text(encoding="utf-8"),
                    )

    def test_module_entry_point_and_examples_in_isolation(self) -> None:
        for desk in ("rates", "cross_asset"):
            example = subprocess.check_output(
                [sys.executable, "-I", "-m", "var_specialists", desk, "--example"], text=True
            )
            self.assertIn("offline", example)

    def test_installed_router_and_session(self) -> None:
        self.assertEqual(var.route_query("NDF"), var.AssetClass.FX)
        self.assertEqual(var.explain_route("WTI").asset_class, var.AssetClass.COMMODITIES)
        with patch.object(implementation, "call_claude", return_value="stubbed answer") as send:
            router = var.VarAgentRouter()
            self.assertEqual(router.ask("credit spread"), "stubbed answer")
            self.assertEqual(router.last_route, var.AssetClass.CREDIT)
            self.assertIn("Credit VaR Specialist", send.call_args.kwargs["system"])
            agent = var.VarSpecialistAgent(config=var.AgentConfig(model="test-model"))
            self.assertEqual(agent.ask("DV01"), "stubbed answer")
            self.assertEqual(send.call_args.kwargs["model"], "test-model")


if __name__ == "__main__":
    main()
