"""Check the shipped instructions and examples, independently of model output."""

import re
from pathlib import Path
from statistics import mean
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]


class MethodologyTests(TestCase):
    def test_shared_prompt_states_loss_tail_and_discrete_shortfall(self) -> None:
        base = (ROOT / "core/base_system_prompt.md").read_text(encoding="utf-8")
        for term in ("L = −X", "−μ", "max(L − q, 0)", "jurisdiction", "reporting date"):
            self.assertIn(term, base)
        self.assertNotIn("E[Loss | Loss > VaR", base)

    def test_every_regulatory_section_identifies_basel_paragraphs(self) -> None:
        prompts = [
            ROOT / "core/base_system_prompt.md",
            *sorted((ROOT / "asset_class").glob("*.md")),
        ]
        self.assertEqual(len(prompts), 7)
        for path in prompts:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                citations = re.findall(r"MAR(\d+)\.\d+", text)
                self.assertTrue(citations)
                for chapter in set(citations):
                    self.assertIn(
                        f"bis.org/committees/bcbs/basel-framework/standard/mar/{chapter}/", text
                    )

    def test_rates_linear_sign_and_units(self) -> None:
        rates = (ROOT / "asset_class/rates_var_specialist.md").read_text(encoding="utf-8")
        self.assertIn("−Σ", rates)
        self.assertNotIn("shift vol surface up/down", rates)
        example = (ROOT / "core/examples/rates.md").read_text(encoding="utf-8")
        self.assertIn(f"−USD {25_000 * 8:,}", example)

    def test_portfolio_example_reconciles_without_subadditivity_assumption(self) -> None:
        cross = (ROOT / "asset_class/cross_asset_var_specialist.md").read_text(encoding="utf-8")
        self.assertNotIn("Always non-negative", cross)
        self.assertNotIn("ES²_reduced", cross)
        example = (ROOT / "core/examples/cross_asset.md").read_text(encoding="utf-8")
        a = [100] * 3 + [0] * 497
        b = [0] * 3 + [100] * 3 + [0] * 494
        total = [x + y for x, y in zip(a, b, strict=True)]
        for name, losses in (("A", a), ("B", b), ("Portfolio", total)):
            ordered = sorted(losses)
            row = [name, losses.count(0), losses.count(100), ordered[494], mean(ordered[-5:])]
            self.assertIn(" ".join(map(str, row)), " ".join(example.split()))
