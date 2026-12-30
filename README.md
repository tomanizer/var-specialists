# VaR Specialists

Investigate a surprising Value at Risk (VaR) result. The kit combines shared
risk methodology with a desk-specific Markdown prompt. Start with two worked
examples, inspect the instructions offline or ask for a review using Claude.

Read the [project overview](docs/project-overview.md) for the design, risk
methodology, three worked cases and guidance on when to use other tools.

**Alpha · 0.1.0a1.** Rates and Cross-Asset are ready for a practitioner pilot.
Equities, FX, Commodities and Credit are experimental. Model answers have yet to
be evaluated. Check calculations independently. The kit cannot value a portfolio,
approve a model or establish regulatory compliance.

## Where to start

- **In a chat or coding assistant**, [try a first review without Python](docs/usage.md).
  Use the shared instructions and [one of six specialists](docs/usage.md#choose-a-desk).
- **In a terminal**, [inspect a worked example offline](#try-a-review-in-one-command)
  or [ask Claude your own question](#optional-chat).
- **In a notebook or application**, [install the package](#install-from-this-checkout)
  and use the [Python API](#python-api) to select a desk and inspect its prompt.

## Try a review in one command

If you need a local copy, run these commands with Git installed.

```bash
git clone https://github.com/tomanizer/var-specialists.git
cd var-specialists
```

From the folder containing this README, use Python 3.11 or later.

```bash
python3 core/var_specialist_agent.py rates --example
```

A bond has positive DV01 of USD 25,000 per bp and the yield rises 8 bp.
The report shows a USD 200,000 gain. The [worked answer](core/examples/rates.md)
shows why first-order P&L is **−USD 200,000** under the stated convention
and what a +1 bp reprice should tell you.

The [Cross-Asset example](core/examples/cross_asset.md) explains how two desks
with zero standalone 99% VaRs can have a combined VaR of 100. Both examples
are static, checked calculations. All four commands below run locally without
a key, an SDK or a model.

```bash
python3 core/var_specialist_agent.py cross_asset --example
python3 core/var_specialist_agent.py --list
python3 core/var_specialist_agent.py --route "What drives an FX swap?"
python3 core/var_specialist_agent.py rates --show-prompt
```

## Install from this checkout

For the console command or Python API, run these commands from the same folder.
On Windows PowerShell, use `py` for `python3` and `.\.venv\Scripts\Activate.ps1`
for the activation step.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
var-specialists --version
python -m var_specialists cross_asset --example
```

The base install has no runtime dependencies. The console command and
`python -m var_specialists` take the same arguments as the source script.
For local prompt editing, use the source script or install with `-e .`.

## Optional chat

**Use synthetic inputs.** Chat sends the composed prompt, your question and
the session's earlier messages to the configured Anthropic endpoint. Custom
Markdown is sent too. Keep real positions, customer data, proprietary methods
and secrets out. Requests can incur charges. Shells may record `--ask` arguments.

Install the chat extra in the same environment and provide `ANTHROPIC_API_KEY`
through your environment or secret manager. These commands make live requests
when you submit a question.

```bash
python -m pip install '.[chat]'
var-specialists rates --ask "My swap book DV01 is USD 40,000 per bp. Can I infer one-day 99% VaR?"
var-specialists cross_asset
```

A useful review should state the conclusion, show the calculation or missing
assumption and propose a check. The default model is `claude-sonnet-5-6`.
Use `--model MODEL_ID` for a model available to your account and `--max-tokens`
to change the 4,096 output-token limit. One-shot mode writes the answer to
stdout and the desk, requested model, prompt fingerprint and status to stderr.
Failed or incomplete replies produce a nonzero exit status in one-shot mode.

For interactive use, choose a desk explicitly or run `var-specialists` for
automatic selection. The CLI shows the first suggestion and requires a desk
when the keywords tie or none match. Use `use rates` before the first answer,
`route` to check the active desk, `reset` to start over and `quit` to exit.
A successful first answer locks the desk until reset. A session holds at most
12 completed turns by default, in memory. There are no automatic request retries.

## Python API

After installation, preview a suggestion and the exact instructions offline.

```python
from var_specialists import AssetClass, VarSpecialistAgent, explain_route

suggestion = explain_route("Key rate DV01 for a swap book")
assert suggestion.asset_class == AssetClass.RATES
session = VarSpecialistAgent(suggestion.asset_class)
print(session.get_system_prompt())
```

- `session.ask(question)` sends a chat request. Own one session per conversation.
  `session.reset()` clears history. A fixed desk stays fixed. Auto selects again.
- `VarAgentRouter().ask(question)` routes each request independently.
  `ask_specific(question, AssetClass.CREDIT)` forces a desk. The router records
  only the last successful desk. Use a separate router per caller if reading
  `last_route`.
- `explain_route` returns matched phrases and a reason. The Python routing
  functions use `cross_asset` as a fallback for `tie` and `no match`. Check the
  reason before sending if you want the same confirmation rule as the CLI.
- `AgentConfig` accepts a model, limits, a desk and local paths for the
  [shared prompt](core/base_system_prompt.md) and [overlays](asset_class/).
  A desk passed directly to the session takes precedence. Missing, empty or
  malformed prompt files stop the request.

## Verify and contribute

```bash
python3 -m unittest discover -v
python3 -m evals.pilot
```

These checks run offline from the checkout. See the [alpha review and release
checks](docs/alpha.md), [blind pilot instructions](evals/README.md),
[original audit](docs/audits/2026-12-29/README.md) and [contributor notes](AGENTS.md).
Licensed under [MIT](LICENSE).
