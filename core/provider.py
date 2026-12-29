"""Anthropic Messages adapter. Import the optional dependency only for chat."""

import os
from typing import cast

DEFAULT_MODEL = "claude-sonnet-5-6"


class ProviderError(RuntimeError):
    """A failed or incomplete model call, safe to display without request data."""


def require_api_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise ProviderError("Set ANTHROPIC_API_KEY in the environment to enable chat.")
    return key


def call_claude(
    messages: list[dict[str, str]],
    system: str,
    model: str = DEFAULT_MODEL,
    *,
    max_tokens: int = 4096,
) -> str:
    """Return a complete text answer or fail without exposing partial output."""
    key = require_api_key()
    try:
        import anthropic
    except ImportError:
        raise ProviderError(
            "Install chat from the repository with python -m pip install '.[chat]'."
        ) from None

    try:
        # Keep retries explicit. A timeout does not mean the provider received nothing.
        with anthropic.Anthropic(api_key=key, timeout=90.0, max_retries=0) as client:
            response = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=cast("list[anthropic.types.MessageParam]", messages),
                system=system or anthropic.omit,
            )
    except anthropic.APITimeoutError:
        raise ProviderError(
            "The model request timed out. Check connectivity before retrying."
        ) from None
    except anthropic.APIConnectionError:
        raise ProviderError("Cannot reach Anthropic. Check your connection.") from None
    except anthropic.APIStatusError as exc:
        detail = {
            400: "Check the model, input size and token limit.",
            401: "Check ANTHROPIC_API_KEY.",
            403: "Check access to the selected model.",
            404: "Check the selected model ID and its availability.",
            429: "Anthropic rate limit reached. Retry later.",
        }.get(exc.status_code, "Check service availability and request settings.")
        raise ProviderError(f"Anthropic returned HTTP {exc.status_code}. {detail}") from None
    except anthropic.AnthropicError:
        raise ProviderError(
            "The Anthropic client failed. Check the SDK and configuration."
        ) from None

    reason = getattr(response, "stop_reason", None)
    if reason == "refusal":
        raise ProviderError("The model refused this request.")
    if reason == "max_tokens":
        raise ProviderError(
            "Answer truncated at max_tokens. Narrow the question or raise the limit."
        )
    if reason == "model_context_window_exceeded":
        raise ProviderError("The context window is full. Reset the conversation.")
    if reason in ("tool_use", "pause_turn", "stop_sequence"):
        raise ProviderError(f"Incomplete model answer (stop reason {reason}).")
    if reason != "end_turn":
        raise ProviderError("Incomplete model answer. The stop reason is missing or unknown.")
    content = getattr(response, "content", None)
    if not isinstance(content, list):
        raise ProviderError("The provider returned a malformed response.")
    pieces = []
    for block in content:
        if not getattr(block, "type", None):
            raise ProviderError("The provider returned a malformed content block.")
        if block.type == "text":
            if not isinstance(getattr(block, "text", None), str):
                raise ProviderError("The provider returned a malformed text block.")
            pieces.append(block.text)
    answer = "\n\n".join(pieces).strip()
    if not answer:
        raise ProviderError("The provider returned no text.")
    return answer
