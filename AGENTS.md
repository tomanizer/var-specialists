# VaR Specialist Agents

Asset-class-specific VaR specialist agents for market risk quantitative development.

## Build & Run

```bash
pip install anthropic
export ANTHROPIC_API_KEY=sk-ant-...

# Interactive CLI (auto-routes by query)
python core/var_specialist_agent.py

# Fixed asset class
python core/var_specialist_agent.py rates
python core/var_specialist_agent.py credit
```

No build step. No database. Single dependency (`anthropic`).

## Architecture

```
core/
  base_system_prompt.md       # Shared VaR foundations inherited by all agents
  var_specialist_agent.py     # Agent module: routing, prompt composition, LLM calls
asset_class/
  rates_var_specialist.md     # IR: yield curves, DV01, swaptions, GIRR
  equities_var_specialist.md  # Equity: factor models, vol surface, dispersion
  fx_var_specialist.md        # FX: spot, NDF, barriers, EM regimes, peg risk
  commodities_var_specialist.md  # Commod: term structure, basis, seasonality
  credit_var_specialist.md    # Credit: CDS, tranches, default, migration, DRC
  cross_asset_var_specialist.md  # Portfolio: aggregation, diversification, correlation
```

Each agent's system prompt = `base_system_prompt.md` + one overlay from `asset_class/`.
The `VarSpecialistAgent` class composes these at runtime. `VarAgentRouter` maintains
a pool of specialists and routes queries by keyword detection.

## Code Conventions

- Python 3.11+. Functional style. Dataclasses for config, no deep class hierarchies.
- Type hints on all function signatures.
- numpy/scipy/pandas for numerical code. No unnecessary dependencies.
- System prompts are markdown files on disk, never inline strings.
- API keys from environment variables only. Never committed.

## Testing

No formal test suite yet. To verify routing:
```python
from core.var_specialist_agent import route_query, AssetClass
assert route_query("key rate DV01 for a swap book") == AssetClass.RATES
assert route_query("crack spread VaR") == AssetClass.COMMODITIES
assert route_query("CDS index tranche") == AssetClass.CREDIT
```

## Key Design Decisions

1. System prompts are the agent — not code. The Python module is thin plumbing.
2. Split by asset class because risk teams are organised that way: rates, equities, FX, commodities, credit.
3. Auto-routing locks the overlay on the first question in a conversation to avoid context-switching mid-dialogue.
4. RAG is optional and not required for standard VaR methodology — frontier LLMs know this domain well.
5. Base prompt carries shared methodology and behavioural rules. Overlays carry only genuinely differentiated asset-class material.

## Domain Glossary

- VaR: Value at Risk — quantile of the P&L distribution
- ES/CVaR/ETL: Expected Shortfall / Conditional VaR / Expected Tail Loss
- FRTB: Fundamental Review of the Trading Book (Basel III.1)
- IMA / SA-TB: Internal Models Approach / Standardised Approach
- GIRR/CSR/EQ/COM/FX: FRTB risk classes
- DV01/KR01/CS01: Basis point sensitivities (rates, key rate, credit spread)
- HS/FHS/MC: Historical Simulation / Filtered HS / Monte Carlo
- RFET/NMRF: Risk Factor Eligibility Test / Non-Modellable Risk Factor
