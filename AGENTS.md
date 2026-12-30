# VaR Specialist Agents

Editable methodology prompts for market risk analysts and quantitative
developers. Start with [README.md](README.md) and the [alpha checks](docs/alpha.md).

## Build and run

Python 3.11+. The source checkout runs without a build step or database.

```bash
python3 core/var_specialist_agent.py rates --example
python3 core/var_specialist_agent.py --route "CDS index tranche"
python3 core/var_specialist_agent.py credit --show-prompt
python3 -m unittest discover -v
python3 -m evals.pilot
```

`python3 -m pip install .` installs the library and `var-specialists` CLI.
Chat has one direct dependency, `anthropic`, installed with
`python3 -m pip install '.[chat]'`. Run `python3 -m unittest tests.sdk_contract -v`
for the offline SDK tests. The interactive CLI is
`python3 core/var_specialist_agent.py [desk]`. Submitting questions and running
the pilot with `--live` send data externally and may incur charges.

## Architecture

- `core/base_system_prompt.md` holds shared methodology and response guidance.
  Each file in `asset_class/` adds only the desk's differentiated material.
  Rates and Cross-Asset are the pilot desks. Equities, FX, Commodities and
  Credit are experimental.
- The prompts are the specialists. Preserve the senior quant role, each
  desk's explicit assignment and how it prioritises an investigation,
  including when a follow-up brings in another market. Keep named models,
  products and desk examples. They guide the model even when the analyst
  omits the technical terms. Pair each method with the problem it helps
  diagnose and a check on its assumptions. Keep routing keywords separate.
  Check role and method instructions with
  `python3 -m unittest tests.test_prompts tests.test_conversations`.
- `core/var_specialist_agent.py` loads the base and exactly one overlay.
  `VarSpecialistAgent` owns one conversation. Auto locks on the first successful
  turn until reset. `VarAgentRouter` starts a fresh session per request.
- `core/routing.py` handles deterministic keyword and product matching.
  Preserve the three examples below. Add regression cases for overlaps,
  ambiguity and ordinary words when changing keywords.
- `core/cli.py` handles the CLI and `core/examples/` contains offline reviews.
  `core/provider.py` imports the optional SDK only on a chat request.
- `pyproject.toml` installs `core/` as `var_specialists` and `asset_class/`
  as its overlay subpackage. Both use the canonical Markdown. Verify
  installed files from outside the checkout using `tests/installed_smoke.py`.

```python
from core.var_specialist_agent import AssetClass, route_query

assert route_query("key rate DV01 for a swap book") == AssetClass.RATES
assert route_query("crack spread VaR") == AssetClass.COMMODITIES
assert route_query("CDS index tranche") == AssetClass.CREDIT
```

## Conventions

- Prefer functions, typed signatures, dataclasses for configuration and
  `pathlib` for files. Keep the client thin. Use NumPy, SciPy or pandas only
  where numerical work warrants them.
- Keep system prompts in editable Markdown files. State units, signs and
  conventions precisely. Check material numerical edits with a worked example.
  Link regulatory claims to the applicable version and paragraph.
- Read API keys from the environment only. Use synthetic cases. Keep
  credentials and pilot outputs out of version control. Keep CI offline
  with respect to inference.

## Glossary

VaR is Value at Risk, a quantile of loss. ES is Expected Shortfall.
HS, FHS and MC mean historical simulation, filtered historical simulation
and Monte Carlo. DV01, KR01 and CS01 measure basis point sensitivities.
FRTB is the Fundamental Review of the Trading Book. IMA and SA distinguish
internal models and standardised approaches. GIRR, CSR, EQ, COM and FX are
market risk classes. RFET is the risk factor eligibility test and NMRF means
non-modellable risk factor.
