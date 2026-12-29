from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from core import var_specialist_agent as var

ROOT = Path(__file__).resolve().parents[1]


class PromptTests(TestCase):
    def test_each_desk_loads_base_and_only_its_own_overlay(self) -> None:
        base = (ROOT / "core/base_system_prompt.md").read_text(encoding="utf-8")
        for desk in var.AssetClass:
            if desk == var.AssetClass.AUTO:
                continue
            with self.subTest(desk=desk):
                path = ROOT / "asset_class" / f"{desk.value}_var_specialist.md"
                overlay = path.read_text(encoding="utf-8")
                self.assertTrue(overlay.strip())
                self.assertEqual(
                    var.VarSpecialistAgent(desk).get_system_prompt(),
                    base + "\n\n" + "=" * 80 + "\n\n" + overlay,
                )

    def test_unresolved_auto_does_not_pretend_to_have_a_specialist(self) -> None:
        agent = var.VarSpecialistAgent()
        with self.assertRaisesRegex(ValueError, "asset class"):
            agent.get_system_prompt()
        with self.assertRaises(ValueError):
            var.compose_system_prompt(var.AssetClass.AUTO, agent.config)
        self.assertIn("Rates", agent.get_system_prompt(var.AssetClass.RATES))
        self.assertIsNone(agent.active_asset_class)

    def test_bad_custom_content_cannot_silently_fall_back_or_send(self) -> None:
        directory = Path(self.enterContext(TemporaryDirectory()))
        base = directory / "custom.md"
        overlay = directory / "rates_var_specialist.md"
        cfg = var.AgentConfig(base_prompt_path=base, overlay_dir=directory)
        base.write_text("Common", encoding="utf-8")
        with patch.object(var, "call_claude") as send:
            for content in (None, b" \n", b"\xff"):
                with self.subTest(content=content):
                    if content is not None:
                        overlay.write_bytes(content)
                    with self.assertRaisesRegex((OSError, ValueError), "rates_var_specialist"):
                        var.VarSpecialistAgent(config=cfg).ask("DV01")
            overlay.write_text("Desk", encoding="utf-8")
            base.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "custom.md"):
                var.VarSpecialistAgent(var.AssetClass.RATES, cfg)
            send.assert_not_called()

    def test_fixed_session_inspects_exact_prompt_even_if_source_changes(self) -> None:
        path = Path(self.enterContext(TemporaryDirectory())) / "custom.md"
        path.write_text("Revision one", encoding="utf-8")
        cfg = replace(var.AgentConfig(), base_prompt_path=path)
        agent = var.VarSpecialistAgent(var.AssetClass.RATES, cfg)
        path.write_text("Revision two", encoding="utf-8")
        self.assertTrue(agent.get_system_prompt().startswith("Revision one"))
        self.assertTrue(agent.get_system_prompt(var.AssetClass.FX).startswith("Revision two"))
        self.assertEqual(agent.active_asset_class, var.AssetClass.RATES)
