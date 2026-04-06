# VaR Specialist Agents

Asset-class-specific VaR specialist agents with automatic routing.

## Architecture

```
var_specialist_agents/
├── core/
│   ├── base_system_prompt.md       # Shared VaR foundations (all agents inherit this)
│   └── var_specialist_agent.py     # Agent module with routing
├── asset_class/
│   ├── rates_var_specialist.md     # IR: curves, DV01, swaptions, GIRR
│   ├── equities_var_specialist.md  # Equity: factor models, vol surface, dispersion
│   ├── fx_var_specialist.md        # FX: spot, NDF, barriers, EM regimes, peg risk
│   ├── commodities_var_specialist.md  # Commod: term structure, basis, seasonality
│   ├── credit_var_specialist.md    # Credit: CDS, tranches, default, migration
│   └── cross_asset_var_specialist.md  # Portfolio: aggregation, diversification, correlation
├── CLAUDE.md                       # Claude Code instructions
├── AGENTS.md                       # Cross-tool standard (Cursor, OpenCode, Copilot, Codex)
├── .github/
│   └── copilot-instructions.md     # GitHub Copilot-specific instructions
└── README.md
```

Each agent's system prompt = `base_system_prompt.md` + one asset class overlay.
The base carries shared methodology (parametric, HS, MC, backtesting, regulation).
The overlay adds asset-class-specific risk factors, sensitivities, pitfalls, and
regulatory treatment (FRTB risk class specifics).

## Why Split by Asset Class

1. **Focused context**: A rates query gets rates conventions (DV01, key rates, absolute
   returns for negative rates) without equities noise (beta, factor models, dividend risk).
2. **Correct defaults**: Each specialist assumes the right risk factors, return conventions,
   and regulatory treatment without being told.
3. **Mirrors the real org**: Risk teams are organised by asset class. The agent speaks the
   desk's language.
4. **Token efficiency**: Smaller, tighter prompts. No wasted tokens on irrelevant material.

## Quick Start

```bash
pip install anthropic
export ANTHROPIC_API_KEY=sk-ant-...

# Auto-routing (detects asset class from your question)
python core/var_specialist_agent.py

# Fixed asset class
python core/var_specialist_agent.py rates
python core/var_specialist_agent.py credit
```

## Usage in Code

```python
from core.var_specialist_agent import VarSpecialistAgent, AssetClass

# Auto-route
agent = VarSpecialistAgent()
agent.ask("How should I model VaR for a crack spread book?")
print(agent.active_asset_class)  # AssetClass.COMMODITIES

# Fixed
agent = VarSpecialistAgent(asset_class=AssetClass.RATES)
agent.ask("Explain key rate DV01 VaR for a swap portfolio")

# Multi-agent router (stateless per query, good for tool integration)
from core.var_specialist_agent import VarAgentRouter

router = VarAgentRouter()
router.ask("What's the right VaR model for a CDS index book?")  # -> CREDIT
router.ask("How do I capture Samuelson effect in gas VaR?")      # -> COMMODITIES
```

---

## Using This Repo with AI Coding Tools

This repo ships with instruction files for every major AI coding tool. The goal:
when you open this repo in any tool, the AI already knows it's a quant finance
project, understands the architecture, and writes code in the right style.

### Claude Code

Claude Code reads `CLAUDE.md` from the project root automatically at session start.

```bash
git clone https://github.com/yourorg/var-specialist-agents.git
cd var-specialist-agents
claude
```

Claude Code will pick up `CLAUDE.md` and understand the project structure,
domain terminology, and code conventions immediately.

**What `CLAUDE.md` provides:**
- Project architecture and file layout
- Code style rules (functional Python, type hints, pathlib)
- Domain glossary (VaR, ES, FRTB, DV01, etc.)
- Hard rules (no hardcoded keys, prompts in markdown not inline strings)

**Tips:**
- Use `#` in the CLI to add memory notes (e.g., "I'm focused on the rates overlay")
- Use `/compact` when context gets long during a session
- Tell Claude Code to read the relevant `asset_class/*.md` overlay before editing it

### Cursor

Cursor reads `AGENTS.md` from the project root automatically. It also supports
rules in `.cursor/rules/` for more granular control.

```bash
cursor var-specialist-agents/
```

`AGENTS.md` is picked up for all AI interactions — chat, inline completions, and agent mode.

**Optional: add Cursor-native rules** in `.cursor/rules/` for path-specific behaviour:

```markdown
<!-- .cursor/rules/prompt-editing.mdc -->
---
globs: ["asset_class/*.md", "core/base_system_prompt.md"]
---
When editing VaR specialist system prompts:
- Maintain exact mathematical notation.
- Every risk factor and pitfall must be specific to the asset class.
- Do not add generic material that belongs in the base prompt.
```

**Note:** Cursor still supports the legacy `.cursorrules` file but recommends migrating
to `.cursor/rules/`. `AGENTS.md` works alongside both.

### OpenCode

OpenCode reads `AGENTS.md` from the project root (falls back to `CLAUDE.md` if absent).

```bash
cd var-specialist-agents
opencode
```

**Custom agent definition** — create `.opencode/agents/var-specialist.md`:

```markdown
---
description: "VaR methodology specialist for market risk"
model: "claude-sonnet-4-20250514"
temperature: 0.1
tools:
  - read
  - write
  - bash
---

You are a VaR specialist agent. Before answering, read the relevant system prompt:
1. Always read `core/base_system_prompt.md` first
2. Then the appropriate `asset_class/*.md` overlay based on the query
```

This registers a named agent you can switch to with Tab or invoke with `@var-specialist`.

**Skills**: Create `.opencode/skills/var-review/SKILL.md` for a reusable skill that
reviews VaR implementations against the system prompts.

OpenCode also supports loading additional instruction files via `opencode.json`:

```json
{
  "instructions": [
    "core/base_system_prompt.md",
    "asset_class/rates_var_specialist.md"
  ]
}
```

### GitHub Copilot

Copilot reads `.github/copilot-instructions.md` from the repo root. This repo ships
with one pre-configured. It also reads `AGENTS.md` as a secondary source.

Works automatically in VS Code, JetBrains, Neovim, and GitHub.com when the repo is open.

**Path-specific instructions** — create files in `.github/instructions/`:

```markdown
<!-- .github/instructions/system-prompts.instructions.md -->
---
applyTo: "asset_class/**/*.md"
---
These are VaR specialist system prompts. When editing:
- Maintain exact mathematical notation.
- Items must be specific to the asset class, not generic.
- Pitfalls should describe real production issues.
```

**Copilot tips for this repo:**
- Keep `.github/copilot-instructions.md` concise — Copilot works best with focused instructions
- `AGENTS.md` supplements it with fuller context for agent-mode tasks
- Enable "Use Instruction Files" in VS Code settings if not already on

### OpenAI Codex

Codex reads `AGENTS.md` from the project root as its primary instruction source.

```bash
# Clone and Codex picks up AGENTS.md automatically
git clone https://github.com/yourorg/var-specialist-agents.git
```

Codex supports hierarchical `AGENTS.md` — you can add one inside `asset_class/` or
any subdirectory, and Codex reads the nearest one to where it's working.

---

## Instruction File Summary

| Tool | Primary File | Also Reads | Notes |
|------|-------------|------------|-------|
| **Claude Code** | `CLAUDE.md` | — | Auto-loaded at session start |
| **Cursor** | `AGENTS.md` | `.cursor/rules/*.mdc` | AGENTS.md is cross-tool; rules are Cursor-native |
| **OpenCode** | `AGENTS.md` | `CLAUDE.md` (fallback) | First match wins; AGENTS.md takes precedence |
| **GitHub Copilot** | `.github/copilot-instructions.md` | `AGENTS.md` | Both read; copilot-instructions is repo-wide |
| **OpenAI Codex** | `AGENTS.md` | — | Supports hierarchical AGENTS.md per directory |

All five tools work out of the box when you clone this repo. No manual configuration needed.

---

## Integration Patterns

### As an MCP Tool
```python
from mcp.server.fastmcp import FastMCP
from core.var_specialist_agent import VarAgentRouter

mcp = FastMCP("var-specialist")
router = VarAgentRouter()

@mcp.tool()
def ask_var_specialist(question: str, asset_class: str = "auto") -> str:
    """Ask the VaR specialist. asset_class: rates|equities|fx|commodities|credit|cross_asset|auto"""
    if asset_class == "auto":
        return router.ask(question)
    from core.var_specialist_agent import AssetClass
    return router.ask_specific(question, AssetClass(asset_class))
```

### In Your Multi-Agent Risk Platform
```python
from core.var_specialist_agent import VarAgentRouter

var_router = VarAgentRouter()

def handle_risk_query(query, query_type):
    if query_type == "var_methodology":
        return var_router.ask(query)
    elif query_type == "limit_breach":
        return limits_agent.ask(query)
    elif query_type == "frtb_capital":
        return frtb_agent.ask(query)
```

### As a Claude Project (No Code)
1. Create a Claude.ai Project
2. Paste `base_system_prompt.md` as project instructions
3. Add the relevant asset class overlay below it
4. Every conversation in that project gets the specialist behaviour

For a multi-asset team, create one project per asset class.

---

## Customisation

Edit the overlay files to:
- Add your bank's specific conventions (e.g., "we use 1-day 99% HS VaR with 500-day window")
- Add internal model names (e.g., "our MC engine is called PRISM, it uses Sobol sequences")
- Emphasise specific products (e.g., add a section on TARF VaR to the FX overlay)
- Add desk-specific pitfalls from your experience

The base prompt rarely needs changing — it carries consensus methodology.
The overlays are where institutional knowledge lives.
