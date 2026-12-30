"""Public API for VaR methodology review."""

from .provider import DEFAULT_MODEL, ProviderError
from .routing import AssetClass, Route, explain_route, route_query
from .var_specialist_agent import (
    AgentConfig,
    VarAgentRouter,
    VarSpecialistAgent,
    compose_system_prompt,
)

__version__ = "0.1.0a1"

__all__ = [
    "DEFAULT_MODEL",
    "AgentConfig",
    "AssetClass",
    "ProviderError",
    "Route",
    "VarAgentRouter",
    "VarSpecialistAgent",
    "__version__",
    "compose_system_prompt",
    "explain_route",
    "route_query",
]
