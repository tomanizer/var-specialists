import io
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from core import var_specialist_agent as var

SCRIPT = Path(var.__file__).resolve()


class CLITests(TestCase):
    def run_script(self, *args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
        with TemporaryDirectory() as cwd:
            return subprocess.run(
                [sys.executable, "-B", str(SCRIPT), *args],
                cwd=cwd,
                env={},
                text=True,
                input=stdin,
                capture_output=True,
                timeout=15,
            )

    def test_checkout_help_and_list_from_another_directory(self) -> None:
        help_result = self.run_script("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("--show-prompt", help_result.stdout)
        listing = self.run_script("--list")
        self.assertEqual(listing.returncode, 0)
        for desk in var.OVERLAY_FILES:
            self.assertIn(desk.value, listing.stdout)

    def test_offline_routing_and_inspection_need_neither_sdk_nor_key(self) -> None:
        route = self.run_script("--route", "How do I capture Samuelson effect in gas VaR?")
        self.assertEqual(route.returncode, 0)
        self.assertIn("commodities", route.stdout)
        self.assertIn("samuelson", route.stdout)
        result = self.run_script("fx", "--show-prompt")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.strip(),
            var.VarSpecialistAgent(var.AssetClass.FX).get_system_prompt().strip(),
        )

    def test_examples_are_labelled_and_reproducible_offline(self) -> None:
        for desk, number in (("rates", "200,000"), ("cross_asset", "−100")):
            with self.subTest(desk=desk):
                example = self.run_script(desk, "--example")
                self.assertEqual(example.returncode, 0)
                self.assertIn("offline", example.stdout.lower())
                self.assertIn(number, example.stdout)

    def test_cannot_send_ambiguous_one_shot_or_show_unresolved_prompt(self) -> None:
        for args in (("--ask", "FX or equity?"), ("--show-prompt",), ("wrongdesk",)):
            result = self.run_script(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertNotIn("ANTHROPIC_API_KEY", result.stderr)

    def test_missing_key_is_actionable_without_request_contents(self) -> None:
        result = self.run_script("rates", "--ask", "private input")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ANTHROPIC_API_KEY", result.stderr)
        self.assertNotIn("private input", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_legacy_invocation_quit_reset_and_routing(self) -> None:
        result = self.run_script("rates", stdin="route\nreset\nroute\nquit\n")
        self.assertEqual(result.returncode, 0)
        self.assertGreaterEqual(result.stdout.lower().count("rates"), 2)

    def test_one_shot_has_clean_stdout_and_reports_provenance(self) -> None:
        from core.cli import main

        out, err = io.StringIO(), io.StringIO()
        with patch.object(var, "call_claude", return_value="review") as call:
            with redirect_stdout(out), redirect_stderr(err):
                self.assertEqual(main(["--ask", "NDF", "--model", "custom"]), 0)
        self.assertEqual(out.getvalue(), "review\n")
        self.assertEqual(call.call_args.kwargs["model"], "custom")
        for field in ("fx", "custom", "prompt", "complete"):
            self.assertIn(field, err.getvalue())

    def test_auto_chat_handles_ambiguity_and_reset_without_leaking_turns(self) -> None:
        from core.cli import main

        turns = ["FX or equity?", "use equities", "option risk", "NDF", "reset", "NDF", "quit"]
        with patch("builtins.input", side_effect=turns):
            with patch.object(var, "call_claude", return_value="answer") as call:
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    self.assertEqual(main([]), 0)
        requests = [c.kwargs for c in call.call_args_list]
        self.assertEqual([len(r["messages"]) for r in requests], [1, 3, 1])
        self.assertIn("Equities VaR Specialist", requests[0]["system"])
        self.assertEqual(requests[0]["system"], requests[1]["system"])
        self.assertIn("FX VaR Specialist", requests[2]["system"])
