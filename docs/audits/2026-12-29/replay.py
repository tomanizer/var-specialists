"""Replay the 8a70d95 audit on the local source. Exit status only covers execution."""

import os
import re
import sys
from collections.abc import Callable
from copy import deepcopy
from inspect import signature
from math import exp
from pathlib import Path
from statistics import NormalDist
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from core import var_specialist_agent as var  # noqa: E402

# Five hand-labelled examples per specialist. Include the three AGENTS.md
# checks and the README's two router examples alongside deliberately hard cases.
CASES = {
    "rates": (
        "key rate DV01 for a swap book",
        "How should I model a SOFR swaption?",
        "Should I use absolute returns for negative rates?",
        "How should I bucket KR01?",
        "Is the yield curve covariance stable?",
    ),
    "equities": (
        "How should I model single stock VaR?",
        "What drives VIX risk?",
        "Variance swap VaR",
        "Small cap equity VaR",
        "How do I stress dividend risk?",
    ),
    "fx": (
        "How should I model an NDF?",
        "FX swap VaR",
        "How should I stress EUR/USD barriers?",
        "How should I stress EURUSD barriers?",
        "How should I model a peg break?",
    ),
    "commodities": (
        "crack spread VaR",
        "How do I capture Samuelson effect in gas VaR?",
        "How do I model Samuelson effect in gas VaR?",
        "Calendar spread in WTI futures",
        "How should I stress copper backwardation?",
    ),
    "credit": (
        "CDS index tranche",
        "What's the right VaR model for a CDS index book?",
        "Credit default swap VaR",
        "How should I model CS01?",
        "How should I stress a fallen angel?",
    ),
    "cross_asset": (
        "How do I aggregate VaR across my rates and credit desks?",
        "How do I measure diversification benefit?",
        "Capital allocation across desks",
        "Component VaR via Euler allocation",
        "How should I model equity and credit risk jointly?",
    ),
}


def boundary_experiment(question: str) -> var.AssetClass:
    """Change only the match rule. Preserve the two stem matches and tie order."""
    scores: dict[var.AssetClass, int] = {}
    for desk, words in var.ROUTING_KEYWORDS:
        for word in words:
            suffix = r"\w*" if word in {"aggregat", "delta hedg"} else ""
            pattern = r"(?<!\w)" + re.escape(word) + suffix + r"(?!\w)"
            if re.search(pattern, question.lower()):
                scores[desk] = scores.get(desk, 0) + 1
    return max(scores, key=scores.__getitem__, default=var.AssetClass.CROSS_ASSET)


def routing(route: Callable[[str], var.AssetClass]) -> None:
    print(getattr(route, "__name__", type(route).__name__))
    hits = 0
    for expected, questions in CASES.items():
        correct = 0
        for question in questions:
            actual = route(question).value
            if actual == expected:
                correct += 1
            else:
                print(f"  {question!r} -> {actual} (expected {expected})")
        print(f"{expected} {correct}/{len(questions)}")
        hits += correct
    print(f"Total {hits}/{sum(map(len, CASES.values()))}")
    # Same keyword and sentence, only the verb changes. This probes stability
    # on the router's own vocabulary, independent of the labels above.
    pairs = [
        (desk, route(f"How do I model {word} risk?"), route(f"How do I capture {word} risk?"))
        for desk, words in var.ROUTING_KEYWORDS
        for word in words
    ]
    print("Model matches", sum(a == desk for desk, a, _ in pairs), "of", len(pairs))
    print("Capture matches", sum(b == desk for desk, _, b in pairs), "of", len(pairs))
    print("Routes changed", sum(a != b for _, a, b in pairs))


def config() -> var.AgentConfig:
    return var.AgentConfig(
        base_prompt_path=ROOT / "core/base_system_prompt.md",
        overlay_dir=ROOT / "asset_class",
    )


def prompts() -> None:
    defaults = var.AgentConfig()
    print("Default base exists", defaults.base_prompt_path.is_file())
    print("Default overlay directory exists", defaults.overlay_dir.is_dir())
    fixed = config()
    base_only = var.AgentConfig(base_prompt_path=fixed.base_prompt_path)
    for label, cfg in (("Correct base path only", base_only), ("Correct both", fixed)):
        count = 0
        for ac, filename in var.OVERLAY_FILES.items():
            expected = (fixed.overlay_dir / filename).read_text(encoding="utf-8")
            if expected and var.compose_system_prompt(ac, cfg).endswith(expected):
                count += 1
        print(f"{label} -> {count}/{len(var.OVERLAY_FILES)} include expected overlay")


def conversations() -> None:
    requests: list[tuple[list[dict], str]] = []

    def record(messages: list[dict], system: str, **kwargs: object) -> str:
        requests.append((deepcopy(messages), system))
        return "synthetic answer"

    with patch.object(var, "call_claude", side_effect=record):
        cfg = config()
        router = var.VarAgentRouter(cfg)
        router.ask("CDS caller A")
        router.ask("FX caller B")
        print("Caller config after two routes", cfg.asset_class)
        router.ask("CDS caller C")
        print("Third router request", requests[-1][0])
        cfg = config()
        cfg.asset_class = var.AssetClass.RATES
        print("Config-only Rates becomes", var.VarSpecialistAgent(config=cfg).config.asset_class)
        agent = var.VarSpecialistAgent(config=config())
        agent.ask("crack spread VaR")
        print("Inspection matches sent prompt", agent.get_system_prompt() == requests[-1][1])
        agent.ask("CDS")
        print("Route after follow-up", agent.active_asset_class)
        agent.reset()
        agent.ask("CDS")
        print("Route after reset", agent.active_asset_class)
        agent.reset()
        with patch.object(var, "call_claude", side_effect=TimeoutError):
            try:
                agent.ask("FX failed turn")
            except TimeoutError:
                pass
        agent.ask("CDS retry")
        print("After timeout", agent.active_asset_class, requests[-1][0])


@patch.dict(os.environ, {"ANTHROPIC_API_KEY": "synthetic"}, clear=True)
def provider() -> None:
    try:
        import anthropic
        from anthropic.resources import Messages
    except ImportError:
        print("SDK signature check skipped")
    else:
        print("SDK", anthropic.__version__)
        method = signature(Messages.create)
        print("Accepts temperature by name", "temperature" in method.parameters)
        with patch.object(anthropic, "Anthropic") as constructor:
            constructor.return_value.__enter__.return_value = constructor.return_value
            constructor.return_value.messages.create.return_value = SimpleNamespace(
                content=[SimpleNamespace(type="text", text="ok")], stop_reason="end_turn"
            )
            var.call_claude([], "synthetic")
            sent = constructor.return_value.messages.create.call_args.kwargs
            try:
                method.bind(None, **sent)
            except TypeError as exc:
                print("Actual request signature mismatch", exc)
    sdk = MagicMock()
    sdk.Anthropic.return_value.__enter__.return_value = sdk.Anthropic.return_value
    create = sdk.Anthropic.return_value.messages.create
    with patch.dict(sys.modules, {"anthropic": sdk}):
        for reason, texts in (
            ("end_turn", ["one", "two"]),
            ("max_tokens", ["partial"]),
            ("refusal", []),
        ):
            blocks = [SimpleNamespace(type="text", text=t) for t in texts]
            create.return_value = SimpleNamespace(content=blocks, stop_reason=reason)
            try:
                print(reason, texts, "->", var.call_claude([], "synthetic"))
            except (IndexError, AttributeError, RuntimeError) as exc:
                print(reason, texts, "->", type(exc).__name__)


def arithmetic() -> None:
    print("Normal 99% loss VaR for P&L N(1, 2²)", NormalDist(-1, 2).inv_cdf(0.99))
    print("First-order bond P&L (USD)", -25_000 * 8)
    print("Equity variance (USD²)", (200 * 0.01) ** 2 + 2 * (100 * 0.02) ** 2)
    print("FX inverse return", f"{1.20 / 1.08 - 1:+.2%}")
    print("Gasoline minus crude (USD)", f"{42 * 0.03 - 1.10:+.2f}")
    print("Five-year implied PD at 120bp and 40% recovery", 1 - exp(-0.012 / 0.6 * 5))
    # Basel MAR33.15, as linked in prompt-review.md.
    print("IMCC for 80 unconstrained and 120 summed constrained", 0.5 * (80 + 120))
    # 500 equiprobable losses, inverse empirical CDF and the worst five for ES.
    a = [100] * 3 + [0] * 497
    b = [0] * 3 + [100] * 3 + [0] * 494
    for label, losses in (
        ("A", a),
        ("B", b),
        ("joint", [x + y for x, y in zip(a, b, strict=True)]),
    ):
        ordered = sorted(losses)
        print(label, "VaR99", ordered[494], "ES99", sum(ordered[-5:]) / 5)


if __name__ == "__main__":
    routing(var.route_query)
    routing(boundary_experiment)
    prompts()
    conversations()
    provider()
    arithmetic()
