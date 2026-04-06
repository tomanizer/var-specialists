# VaR Specialist Agents

Asset-class-specific VaR specialist agents for market risk quantitative development.

## Project

This repo contains system prompts and a Python agent module for building
specialist AI agents covering Value-at-Risk methodologies across rates,
equities, FX, commodities, credit, and cross-asset aggregation.

## Architecture

- `core/base_system_prompt.md` — shared VaR methodology (parametric, HS, MC, backtesting, FRTB)
- `core/var_specialist_agent.py` — agent module with asset class routing
- `asset_class/*.md` — asset-class overlays (rates, equities, fx, commodities, credit, cross_asset)
- Each agent = base prompt + one overlay, composed at runtime

## Code Style

- Python, functional style. No unnecessary classes or abstractions.
- Type hints on function signatures. Dataclasses for configuration.
- numpy/scipy/pandas for numerical work. No torch unless explicitly needed.
- Clean imports, no star imports.
- f-strings over format(). Pathlib over os.path.

## Commands

- `python core/var_specialist_agent.py` — interactive CLI (auto-routing)
- `python core/var_specialist_agent.py rates` — fixed asset class mode
- `pip install anthropic` — only hard dependency for agent module

## Rules

- Never hardcode API keys. Always read from environment variables.
- System prompts live in markdown files, not inline strings. Keep them editable without code changes.
- The agent module must work with zero dependencies beyond `anthropic`. RAG features are optional.
- When editing system prompts: be precise and technical. No filler, no generic AI safety disclaimers. These prompts talk to quants.
- Test routing logic if you change ROUTING_KEYWORDS.

## Domain Context

This is a quantitative finance project. Key terminology:
- VaR = Value at Risk, ES = Expected Shortfall, FRTB = Fundamental Review of the Trading Book
- DV01/PV01 = dollar value of a basis point, CS01 = credit spread sensitivity
- HS = Historical Simulation, MC = Monte Carlo, FHS = Filtered Historical Simulation
- GIRR/CSR/EQ/COM/FX = FRTB risk classes
- IMA = Internal Models Approach, SA-TB = Standardised Approach for the Trading Book
