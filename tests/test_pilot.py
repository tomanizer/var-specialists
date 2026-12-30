"""Exercise the repository pilot using a synthetic provider and reviewer."""

import csv
import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from core.provider import ProviderError
from evals import pilot


class PilotTests(TestCase):
    def setUp(self) -> None:
        self.run_dir = Path(self.enterContext(TemporaryDirectory())) / "trial"
        self.send = self.enterContext(patch.object(pilot, "call_claude", return_value="test reply"))
        self.enterContext(patch.object(pilot, "version", return_value="test-sdk"))
        self.enterContext(patch.dict(os.environ, {"ANTHROPIC_API_KEY": self.id()}, clear=True))
        self.log = self.enterContext(redirect_stdout(io.StringIO()))
        self.errors = self.enterContext(redirect_stderr(io.StringIO()))

    def test_default_is_offline_and_validates_the_complete_pilot(self) -> None:
        self.assertEqual(pilot.main([]), 0)
        self.send.assert_not_called()
        self.assertIn("8 cases", self.log.getvalue())
        self.assertIn("24", self.log.getvalue())

    def test_missing_credentials_do_not_create_an_abandoned_run(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(pilot.main(["--live", str(self.run_dir)]), 1)
        self.assertIn("ANTHROPIC_API_KEY", self.errors.getvalue())
        self.assertFalse(self.run_dir.exists())
        self.send.assert_not_called()

    def test_fresh_prompts_no_rubric_or_key_exposed(self) -> None:
        self.assertEqual(pilot.main(["--live", str(self.run_dir), "--model", "demo"]), 0)
        self.assertEqual(self.send.call_count, 24)
        with pilot.CASES.open(encoding="utf-8") as file:
            cases = list(csv.DictReader(file))
        for case in cases:
            requests = [
                call.kwargs
                for call in self.send.call_args_list
                if call.kwargs["messages"] == [{"role": "user", "content": case["question"]}]
            ]
            self.assertEqual(len(requests), 3)
            self.assertEqual({r["model"] for r in requests}, {"demo"})
            systems = sorted((r["system"] for r in requests), key=len)
            self.assertEqual(systems[0], "")
            self.assertTrue(systems[2].startswith(systems[1]))
            self.assertIn("Base System Prompt", systems[1])
            self.assertNotIn("Asset Class Overlay", systems[1])
            self.assertIn("Asset Class Overlay", systems[2])
            self.assertNotIn(case["expected_reasoning"], systems[2])
        answers = (self.run_dir / "answers.txt").read_text(encoding="utf-8")
        self.assertEqual(answers.count("test reply"), 24)
        self.assertNotIn("specialist", answers.lower())
        for path in self.run_dir.iterdir():
            self.assertNotIn(self.id(), path.read_text(encoding="utf-8"))

    def test_interrupted_run_cannot_be_scored_or_overwritten(self) -> None:
        self.send.side_effect = ["first answer", ProviderError("service failed")]
        self.assertEqual(pilot.main(["--live", str(self.run_dir)]), 1)
        self.assertIn("first answer", (self.run_dir / "answers.txt").read_text(encoding="utf-8"))
        self.assertEqual(pilot.main(["--score", str(self.run_dir)]), 1)
        self.assertEqual(pilot.main(["--live", str(self.run_dir)]), 1)
        self.assertEqual(self.send.call_count, 2)

    def test_scoring_rejects_blank_and_duplicate_rows_and_overrides_material_errors(self) -> None:
        self.assertEqual(pilot.main(["--live", str(self.run_dir)]), 0)
        self.send.reset_mock()
        self.assertEqual(pilot.main(["--score", str(self.run_dir)]), 1)
        key = json.loads((self.run_dir / "key.json").read_text(encoding="utf-8"))
        path = self.run_dir / "scores.csv"
        with path.open(encoding="utf-8", newline="") as file:
            header, *rows = list(csv.reader(file))
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            for case, label, *_ in rows:
                specialist = key["assignments"][case][label] == "specialist"
                writer.writerow(
                    [case, label, 1, 1, int(specialist), int(specialist and case == "R1")]
                )
        self.assertEqual(pilot.main(["--score", str(self.run_dir)]), 0)
        output = self.log.getvalue()
        self.assertIn("rates: HOLD", output)
        self.assertIn("cross_asset: RETEST", output)
        self.assertIn("wins=3 losses=1", output)
        with path.open("a", encoding="utf-8", newline="") as file:
            csv.writer(file).writerow(["R1", "A", 1, 1, 1, 0])
        self.assertEqual(pilot.main(["--score", str(self.run_dir)]), 1)
        self.send.assert_not_called()
