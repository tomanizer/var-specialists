"""Asset-specific VaR conversations and independent one-shot requests."""

from __future__ import annotations

from dataclasses import dataclass, replace
from importlib.resources import files
from pathlib import Path

if __name__ == "__main__":
    if __package__:
        from .cli import main
    else:  # Preserve python core/var_specialist_agent.py from a source checkout.
        import sys

        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from core.cli import main

    raise SystemExit(main())

from .provider import DEFAULT_MODEL, call_claude
from .routing import ROUTING_KEYWORDS, AssetClass, explain_route, route_query

__all__ = [
    "ROUTING_KEYWORDS",
    "AgentConfig",
    "AssetClass",
    "VarAgentRouter",
    "VarSpecialistAgent",
    "call_claude",
    "compose_system_prompt",
    "explain_route",
    "route_query",
]

OVERLAY_FILES = {
    desk: f"{desk.value}_var_specialist.md" for desk in AssetClass if desk != AssetClass.AUTO
}

PROMPTS_DIR = Path(__file__).resolve().parent
BASE_PROMPT_PATH = PROMPTS_DIR / "base_system_prompt.md"
# Setuptools maps the sibling overlays to a subpackage in wheel and editable installs.
OVERLAY_DIR = (
    PROMPTS_DIR.parent / "asset_class"
    if __package__ == "core"
    else Path(str(files(f"{__package__}.asset_class")))
)


@dataclass
class AgentConfig:
    model: str = DEFAULT_MODEL
    max_tokens: int = 4096
    asset_class: AssetClass = AssetClass.AUTO
    base_prompt_path: Path = BASE_PROMPT_PATH
    overlay_dir: Path = OVERLAY_DIR
    max_turns: int = 12

    def __post_init__(self) -> None:
        if not self.model.strip():
            raise ValueError("Choose a model.")
        if any(type(n) is not int or n <= 0 for n in (self.max_turns, self.max_tokens)):
            raise ValueError("Turn and token limits must be positive integers.")


def load_prompt(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Prompt is not valid UTF-8: {path}") from exc
    if not text.strip():
        raise ValueError(f"Prompt is empty: {path}")
    return text


def compose_system_prompt(asset_class: AssetClass, config: AgentConfig) -> str:
    """Load exactly the shared instructions and one resolved specialist."""
    desk = AssetClass(asset_class)
    if desk == AssetClass.AUTO:
        raise ValueError("Choose an asset class or route a question first.")
    base = load_prompt(config.base_prompt_path)
    overlay = load_prompt(config.overlay_dir / OVERLAY_FILES[desk])
    return f"{base}\n\n{'=' * 80}\n\n{overlay}"


class VarSpecialistAgent:
    """One conversation for one caller. Auto locks on the first successful turn."""

    def __init__(
        self, asset_class: AssetClass | None = None, config: AgentConfig | None = None
    ) -> None:
        options = config or AgentConfig()
        selected = options.asset_class if asset_class is None else asset_class
        self.config = replace(options, asset_class=AssetClass(selected))
        self.conversation: list[dict[str, str]] = []
        self._resolved_class: AssetClass | None = None
        self._system_prompt: str | None = None
        if self.config.asset_class != AssetClass.AUTO:
            self._system_prompt = compose_system_prompt(self.config.asset_class, self.config)
            self._resolved_class = self.config.asset_class

    @property
    def active_asset_class(self) -> AssetClass | None:
        return self._resolved_class

    def ask(self, question: str) -> str:
        if not question.strip():
            raise ValueError("Enter a non-empty question.")
        if len(self.conversation) >= 2 * self.config.max_turns:
            raise ValueError("Conversation limit reached. Use reset to start again.")

        desk = self._resolved_class or route_query(question)
        system = self._system_prompt or compose_system_prompt(desk, self.config)
        messages = [*self.conversation, {"role": "user", "content": question}]
        answer = call_claude(
            messages=messages,
            system=system,
            model=self.config.model,
            max_tokens=self.config.max_tokens,
        )
        # Nothing, including a new route, is committed until the reply is complete.
        self.conversation = [*messages, {"role": "assistant", "content": answer}]
        self._resolved_class = desk
        self._system_prompt = system
        return answer

    def reset(self) -> None:
        """Clear history and allow an automatic session to choose a new desk."""
        self.conversation = []
        if self.config.asset_class == AssetClass.AUTO:
            self._system_prompt = None
            self._resolved_class = None

    def get_system_prompt(self, asset_class: AssetClass | None = None) -> str:
        """Inspect the exact active prompt, or preview another desk without switching."""
        desk = self._resolved_class if asset_class is None else asset_class
        if self._system_prompt is not None and desk == self._resolved_class:
            return self._system_prompt
        return compose_system_prompt(desk or AssetClass.AUTO, self.config)


class VarAgentRouter:
    """Route independent requests. Only the last successful desk is retained."""

    def __init__(self, config: AgentConfig | None = None) -> None:
        self.config = replace(config) if config is not None else AgentConfig()
        self.last_route: AssetClass | None = None

    def ask(self, question: str) -> str:
        return self.ask_specific(question, AssetClass.AUTO)

    def ask_specific(self, question: str, asset_class: AssetClass) -> str:
        session = VarSpecialistAgent(asset_class, self.config)
        answer = session.ask(question)
        self.last_route = session.active_asset_class
        return answer

    def reset_all(self) -> None:
        self.last_route = None
