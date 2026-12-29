"""Local prompt inspection and optional, explicit Anthropic chat."""

import argparse
import sys
from hashlib import sha256

from . import __version__
from .provider import DEFAULT_MODEL, ProviderError
from .routing import AssetClass, Route, explain_route
from .var_specialist_agent import (
    OVERLAY_FILES,
    PROMPTS_DIR,
    AgentConfig,
    VarSpecialistAgent,
    load_prompt,
)

EXAMPLES = (AssetClass.RATES, AssetClass.CROSS_ASSET)
NOTICE = (
    "Chat sends the prompt, question and session history to the configured Anthropic endpoint. "
    "Use synthetic data."
)


def _arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="var-specialists",
        description="Review VaR methodology. With no action, start an interactive session.",
        epilog=NOTICE,
        allow_abbrev=False,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "desk", nargs="?", choices=[d.value for d in AssetClass], default="auto", type=str.lower
    )
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="list desks offline")
    action.add_argument("--route", metavar="QUESTION", help="suggest a desk offline")
    action.add_argument("--show-prompt", action="store_true", help="print a desk's prompt offline")
    action.add_argument(
        "--example", action="store_true", help="worked example for rates or cross_asset"
    )
    action.add_argument("--ask", metavar="QUESTION", help="send a single question and exit")
    parser.add_argument(
        "--model", default=DEFAULT_MODEL, help="Anthropic model ID (default %(default)s)"
    )
    parser.add_argument("--max-tokens", type=int, default=4096, help="maximum output tokens")
    return parser.parse_args(argv)


def _describe(route: Route) -> str:
    phrases = ", ".join(route.matches)
    detail = f" — {phrases}" if phrases else ""
    return f"{route.asset_class.value} ({route.reason}){detail}"


def _send(agent: VarSpecialistAgent, question: str) -> str:
    if agent.active_asset_class is None:
        suggestion = explain_route(question)
        print(f"Suggested desk: {_describe(suggestion)}", file=sys.stderr)
        if suggestion.reason in ("tie", "no match"):
            raise ValueError("Choose a desk explicitly before sending this question.")

    answer = agent.ask(question)
    fingerprint = sha256(agent.get_system_prompt().encode("utf-8")).hexdigest()[:12]
    desk = agent.active_asset_class
    assert desk is not None  # A successful turn always resolves a desk.
    print(
        f"complete · desk={desk.value} · model={agent.config.model} · prompt={fingerprint}",
        file=sys.stderr,
    )
    return answer


def _chat(config: AgentConfig) -> int:
    agent = VarSpecialistAgent(config=config)
    print(f"VaR Specialists · {config.asset_class.value} · {config.model}")
    print("Commands: route, use <desk>, reset, quit")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        command = question.lower()
        if not question:
            continue
        if command == "quit":
            return 0
        if command == "route":
            print((agent.active_asset_class or AssetClass.AUTO).value)
            continue
        if command == "reset":
            agent = VarSpecialistAgent(config=config)
            print("Conversation cleared.")
            continue
        if command.startswith("use "):
            desk = command[4:].strip()
            if agent.conversation:
                print("Use reset before changing desks.")
            elif desk not in [d.value for d in AssetClass]:
                print("Unknown desk. Use --list to see available desks.")
            else:
                agent = VarSpecialistAgent(AssetClass(desk), config)
                print(f"Selected {desk}.")
            continue
        try:
            print(_send(agent, question))
        except (ValueError, ProviderError) as exc:
            print(f"Error: {exc}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    args = _arguments(argv)
    desk = AssetClass(args.desk)
    try:
        if args.list:
            for name in OVERLAY_FILES:
                stage = "pilot" if name in EXAMPLES else "experimental"
                print(f"{name.value:<14} {stage}")
            return 0
        if args.route is not None:
            print(_describe(explain_route(args.route)))
            return 0
        if args.example:
            if desk not in EXAMPLES:
                raise ValueError("Choose rates or cross_asset for an offline example.")
            print(load_prompt(PROMPTS_DIR / "examples" / f"{desk.value}.md"), end="")
            return 0
        config = AgentConfig(asset_class=desk, model=args.model, max_tokens=args.max_tokens)
        if args.show_prompt:
            print(VarSpecialistAgent(config=config).get_system_prompt(), end="")
            return 0

        print(NOTICE, file=sys.stderr)
        if args.ask is not None:
            print(_send(VarSpecialistAgent(config=config), args.ask))
            return 0
        return _chat(config)
    except (ValueError, OSError, ProviderError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
