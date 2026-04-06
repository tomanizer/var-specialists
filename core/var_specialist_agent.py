"""
var_specialist_agent.py

Reusable VaR specialist agent with asset-class-specific overlays.

The system prompt is composed at runtime: base_system_prompt + asset_class overlay.
This keeps prompts tight and focused — the rates specialist doesn't carry
commodities baggage and vice versa.

Usage:
    from var_specialist_agent import VarSpecialistAgent, AssetClass

    # Specific asset class
    agent = VarSpecialistAgent(asset_class=AssetClass.RATES)
    response = agent.ask("How should I model key rate VaR for a swap book?")

    # Auto-route based on query
    agent = VarSpecialistAgent(asset_class=AssetClass.AUTO)
    response = agent.ask("What's the right VaR approach for a crack spread portfolio?")
    # -> automatically selects COMMODITIES overlay

    # Cross-asset / portfolio level
    agent = VarSpecialistAgent(asset_class=AssetClass.CROSS_ASSET)
    response = agent.ask("How do I aggregate VaR across my rates and credit desks?")
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


# ---------------------------------------------------------------------------
# Asset class definitions
# ---------------------------------------------------------------------------

class AssetClass(str, Enum):
    RATES = "rates"
    EQUITIES = "equities"
    FX = "fx"
    COMMODITIES = "commodities"
    CREDIT = "credit"
    CROSS_ASSET = "cross_asset"
    AUTO = "auto"  # auto-detect from query


OVERLAY_FILES = {
    AssetClass.RATES: "rates_var_specialist.md",
    AssetClass.EQUITIES: "equities_var_specialist.md",
    AssetClass.FX: "fx_var_specialist.md",
    AssetClass.COMMODITIES: "commodities_var_specialist.md",
    AssetClass.CREDIT: "credit_var_specialist.md",
    AssetClass.CROSS_ASSET: "cross_asset_var_specialist.md",
}

# Keywords for auto-routing (order matters — check more specific first)
ROUTING_KEYWORDS: list[tuple[AssetClass, list[str]]] = [
    (AssetClass.RATES, [
        "interest rate", "yield curve", "swap", "swaption", "dv01", "pv01",
        "key rate", "duration", "convexity", "rates book", "bond var",
        "girr", "libor", "sofr", "ois", "xccy", "cross-currency",
        "cap", "floor", "fra", "euribor", "gilt", "treasury curve",
    ]),
    (AssetClass.CREDIT, [
        "credit", "cds", "cdx", "itraxx", "tranche", "default risk",
        "credit spread", "cs01", "jump-to-default", "jtd", "clo", "abs",
        "recovery rate", "base correlation", "drc", "fallen angel",
        "high yield", "investment grade", "csr", "migration",
    ]),
    (AssetClass.COMMODITIES, [
        "commodity", "crude", "oil", "natural gas", "power", "energy var",
        "crack spread", "spark spread", "metals", "gold", "copper",
        "agricultural", "contango", "backwardation", "samuelson",
        "forward curve commodity", "emissions", "carbon",
    ]),
    (AssetClass.FX, [
        "fx", "foreign exchange", "currency", "forex", "ndf",
        "fx option", "fx forward", "eur/usd", "usd/jpy", "em currency",
        "peg", "devaluation", "risk reversal fx", "fx vol",
    ]),
    (AssetClass.EQUITIES, [
        "equity", "equities", "stock", "index var", "vix",
        "equity option", "variance swap", "dispersion", "beta",
        "single stock", "equity vol", "dividend", "skew equity",
        "gamma equity", "delta hedg",
    ]),
    (AssetClass.CROSS_ASSET, [
        "cross-asset", "cross asset", "aggregat", "diversification benefit",
        "firm-wide", "firmwide", "portfolio level", "total var",
        "component var", "capital allocation", "euler",
        "correlation across asset", "multi-asset",
    ]),
]


def route_query(query: str) -> AssetClass:
    """Determine the best asset class overlay for a query based on keyword matching."""
    query_lower = query.lower()
    scores: dict[AssetClass, int] = {}

    for ac, keywords in ROUTING_KEYWORDS:
        score = sum(1 for kw in keywords if kw in query_lower)
        if score > 0:
            scores[ac] = score

    if not scores:
        return AssetClass.CROSS_ASSET  # default to cross-asset for generic questions

    return max(scores, key=scores.get)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

PROMPTS_DIR = Path(__file__).parent
BASE_PROMPT_PATH = PROMPTS_DIR / "core" / "base_system_prompt.md"
OVERLAY_DIR = PROMPTS_DIR / "asset_class"

DEFAULT_MODEL = "claude-sonnet-4-20250514"


@dataclass
class AgentConfig:
    model: str = DEFAULT_MODEL
    temperature: float = 0.1
    max_tokens: int = 4096
    asset_class: AssetClass = AssetClass.AUTO
    base_prompt_path: Path = BASE_PROMPT_PATH
    overlay_dir: Path = OVERLAY_DIR


# ---------------------------------------------------------------------------
# Prompt composition
# ---------------------------------------------------------------------------

def load_prompt(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def compose_system_prompt(asset_class: AssetClass, config: AgentConfig) -> str:
    """Compose base + asset class overlay into a single system prompt."""
    base = load_prompt(config.base_prompt_path)

    if asset_class == AssetClass.AUTO:
        # Can't compose yet — will be resolved per-query
        return base

    overlay_file = OVERLAY_FILES.get(asset_class)
    if overlay_file:
        overlay_path = config.overlay_dir / overlay_file
        if overlay_path.exists():
            overlay = load_prompt(overlay_path)
            return f"{base}\n\n{'='*80}\n\n{overlay}"

    return base


# ---------------------------------------------------------------------------
# LLM call
# ---------------------------------------------------------------------------

def call_claude(messages: list[dict], system: str,
                model: str = DEFAULT_MODEL,
                temperature: float = 0.1,
                max_tokens: int = 4096) -> str:
    """Call Anthropic Messages API."""
    try:
        import anthropic
    except ImportError:
        raise ImportError("pip install anthropic")

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system,
        messages=messages,
    )
    return response.content[0].text


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class VarSpecialistAgent:
    """
    VaR specialist agent with asset-class routing.

    Examples:
        # Fixed asset class
        agent = VarSpecialistAgent(asset_class=AssetClass.RATES)
        agent.ask("Explain key rate VaR for a swap portfolio")

        # Auto-routing
        agent = VarSpecialistAgent()  # defaults to AUTO
        agent.ask("How do I model crack spread VaR?")  # routes to COMMODITIES
        agent.reset()
        agent.ask("What's the right ES model for a CDS book?")  # routes to CREDIT

        # Explicit cross-asset
        agent = VarSpecialistAgent(asset_class=AssetClass.CROSS_ASSET)
        agent.ask("How should I aggregate VaR across desks?")
    """

    def __init__(self, asset_class: AssetClass = AssetClass.AUTO,
                 config: AgentConfig | None = None):
        self.config = config or AgentConfig()
        self.config.asset_class = asset_class
        self.conversation: list[dict] = []
        self._resolved_class: AssetClass | None = None

        # Pre-compose if asset class is fixed
        if asset_class != AssetClass.AUTO:
            self._system_prompt = compose_system_prompt(asset_class, self.config)
            self._resolved_class = asset_class
        else:
            self._system_prompt = None

    @property
    def active_asset_class(self) -> AssetClass | None:
        return self._resolved_class

    def ask(self, question: str) -> str:
        """
        Ask the agent. If asset_class=AUTO, routes on the first question
        and locks the overlay for the rest of the conversation.
        """
        # Auto-route on first question
        if self._system_prompt is None:
            detected = route_query(question)
            self._system_prompt = compose_system_prompt(detected, self.config)
            self._resolved_class = detected

        self.conversation.append({"role": "user", "content": question})

        response = call_claude(
            messages=self.conversation,
            system=self._system_prompt,
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

        self.conversation.append({"role": "assistant", "content": response})
        return response

    def reset(self):
        """Clear conversation. If AUTO, next question will re-route."""
        self.conversation = []
        if self.config.asset_class == AssetClass.AUTO:
            self._system_prompt = None
            self._resolved_class = None

    def get_system_prompt(self, asset_class: AssetClass | None = None) -> str:
        """Inspect the composed system prompt for a given asset class."""
        ac = asset_class or self.config.asset_class
        if ac == AssetClass.AUTO:
            return compose_system_prompt(AssetClass.CROSS_ASSET, self.config)
        return compose_system_prompt(ac, self.config)


# ---------------------------------------------------------------------------
# Multi-agent router (for use in larger orchestration systems)
# ---------------------------------------------------------------------------

class VarAgentRouter:
    """
    Maintains a pool of asset-class specialists.
    Routes each query to the appropriate specialist.
    Useful in multi-agent architectures where the VaR capability
    is one tool among many.

    Usage:
        router = VarAgentRouter()
        answer = router.ask("How should I model key rate VaR?")
        print(f"Routed to: {router.last_route}")
    """

    def __init__(self, config: AgentConfig | None = None):
        self.config = config or AgentConfig()
        self._agents: dict[AssetClass, VarSpecialistAgent] = {}
        self.last_route: AssetClass | None = None

    def _get_agent(self, ac: AssetClass) -> VarSpecialistAgent:
        if ac not in self._agents:
            self._agents[ac] = VarSpecialistAgent(
                asset_class=ac, config=self.config
            )
        return self._agents[ac]

    def ask(self, question: str) -> str:
        ac = route_query(question)
        self.last_route = ac
        agent = self._get_agent(ac)
        return agent.ask(question)

    def ask_specific(self, question: str, asset_class: AssetClass) -> str:
        self.last_route = asset_class
        agent = self._get_agent(asset_class)
        return agent.ask(question)

    def reset_all(self):
        for agent in self._agents.values():
            agent.reset()
        self._agents.clear()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _print_routing_info(ac: AssetClass):
    labels = {
        AssetClass.RATES: "Rates",
        AssetClass.EQUITIES: "Equities",
        AssetClass.FX: "FX",
        AssetClass.COMMODITIES: "Commodities",
        AssetClass.CREDIT: "Credit",
        AssetClass.CROSS_ASSET: "Cross-Asset",
    }
    print(f"  [routed to: {labels.get(ac, ac.value)}]")


if __name__ == "__main__":
    import sys

    # Parse optional asset class argument
    ac = AssetClass.AUTO
    if len(sys.argv) > 1:
        try:
            ac = AssetClass(sys.argv[1].lower())
        except ValueError:
            print(f"Unknown asset class: {sys.argv[1]}")
            print(f"Options: {', '.join(a.value for a in AssetClass)}")
            sys.exit(1)

    if ac == AssetClass.AUTO:
        print("VaR Specialist Agent (auto-routing mode)")
        print("Asset class will be detected from your first question.")
    else:
        print(f"VaR Specialist Agent ({ac.value} mode)")

    print("Commands: 'quit', 'reset', 'route' (show current routing)\n")

    agent = VarSpecialistAgent(asset_class=ac)

    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() == "quit":
            break
        if q.lower() == "reset":
            agent.reset()
            print("Conversation cleared.\n")
            continue
        if q.lower() == "route":
            print(f"  Current: {agent.active_asset_class}")
            continue
        if not q:
            continue

        response = agent.ask(q)
        if agent.active_asset_class:
            _print_routing_info(agent.active_asset_class)
        print(f"\nAgent: {response}\n")
