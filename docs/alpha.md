# 0.1.0a1 · local alpha candidate

The first target user is an individual analyst investigating a surprising
risk result. The [first-run example](../README.md#try-a-review-in-one-command)
should lead to a check they can run against a valuation or scenario output.

## Changes since the [release audit](audits/2026-12-29/README.md)

| Area | Change | Evidence |
| --- | --- | --- |
| First run | Both source and installed commands read the shared instructions plus exactly one specialist. Offline examples and prompt inspection require no credentials. | [Resource tests](../tests/test_prompts.py) and [installed checks](../tests/installed_smoke.py) |
| Isolation | Router calls have independent histories. Only complete session turns affect history or lock the desk. Reset clears the conversation. | [Interleaved callers, failed turns and reset](../tests/test_conversations.py) |
| Desk choice | Whole terms and product phrases reduce accidental matches. Ambiguous CLI questions require a desk before sending. | [Regression cases](../tests/test_routing.py) and [command tests](../tests/test_cli.py) |
| Provider | Chat is optional. Requests use the Messages API without the retired sampling argument. Incomplete, empty or refused responses fail. | [SDK contract](../tests/sdk_contract.py) and [response handling](../tests/test_provider.py) |
| Content | Revised P&L and loss conventions, discrete ES, sensitivity scaling, FX inversion, commodity units, equity covariance, credit intensity and portfolio aggregation. Basel sections cite versioned paragraphs. | [Original counterexamples and sources](audits/2026-12-29/prompt-review.md), [checked examples](../tests/test_methodology.py) and [review cases](audits/2026-12-29/pilot.csv) |

On the original 30 selected questions the revised router matched 30 labels,
up from 18. Switching “model” to “capture” changed 0 of 127 current keyword
routes, compared with 64 of 103 previously. These are development checks
against known cases. Different phrasing and overlapping desks can still
misroute a question. Use an explicit desk when the choice matters.

## Migration notes

- Existing `python3 core/var_specialist_agent.py [desk]` commands and imports
  from `core.var_specialist_agent` work in a checkout. Use `var_specialists`
  for the installed library. Pass `AgentConfig` options by name.
- The SDK is optional. Install `'.[chat]'` from this checkout for live use.
  Remove any `temperature` setting. The model ID is configurable.
- For follow-ups, keep a `VarSpecialistAgent` for one person and conversation.
  A router no longer carries earlier messages into another request.
  An unresolved auto agent needs an explicit desk for prompt inspection.
- Keep chat disabled by installing the base distribution and leaving
  `ANTHROPIC_API_KEY` unset. To roll back, create a fresh environment with a
  previously checked artifact. Keep the artifact and its prompt revision
  together. The pre-alpha commit has the startup and isolation defects
  described in the audit.

## Reproduce the checks

Use a fresh environment from the repository root. The SDK tests use a
local transport, and the default evaluation command only validates the plan.

```bash
python3 -m unittest discover -v
python3 -m evals.pilot
python3 -m pip install '.[chat]' build twine ruff==0.17.8
python3 -m unittest tests.sdk_contract -v
python3 -B docs/audits/2026-12-29/replay.py
ruff check .
ruff format --check .
python3 -m build
python3 -m twine check --strict dist/*.whl dist/*.tar.gz
```

For each new archive, install it into an empty environment outside the
checkout. Run `python -m pip check`, `var-specialists rates --example` and
`python -I /path/to/checkout/tests/installed_smoke.py`. The [CI workflow](../.github/workflows/ci.yml)
performs these checks on both distributions and runs the offline tests on
Python 3.11 through 3.15.

## Before distributing a prerelease

1. Require green CI for the exact revision. Have another analyst install the
   candidate wheel and reproduce both offline examples using the README.
2. If chat is included, confirm model access and a synthetic answer in an
   approved environment. Record the requested model, date, SDK version and
   prompt fingerprint. A mock transport only checks the client.
3. Run the [blind comparison](../evals/README.md) with a practitioner. Review
   any material errors, compare each desk against both controls and repeat
   with unseen questions. Keep the other four overlays experimental pending
   their own cases and review.
4. Record reviewed scope, remaining limitations and the exact wheel digest
   before tagging. Public distribution and any package-index upload are
   separate decisions.

No live answers, end-user results or jurisdiction-specific approvals are
claimed for this candidate.
