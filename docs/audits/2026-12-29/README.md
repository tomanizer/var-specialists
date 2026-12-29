# VaR Specialists release audit

> Historical review of 8a70d95. See the [alpha changes and outstanding checks](../../alpha.md) for the revised code. The replay runs against whichever source checkout contains it.

29 December 2026 · [Reviewed commit 8a70d95](https://github.com/tomanizer/var-specialists/tree/8a70d95a181322752806a25a5ba05c6fb7cd9ff1) · [Prompt findings and numerical checks](prompt-review.md) · [Offline replay](replay.py) · [Eight pilot cases](pilot.csv)

**Hold the first release. Keep the project.** A market risk analyst should be able to bring a synthetic model result, identify the assumption most likely to explain it and leave with a check they can run. The desk prompts have the beginnings of that expertise. Today the documented chat paths fail, separate queries can share history, and some instructions would lead a careful analyst to the wrong answer.

I would release a **versioned VaR methodology review kit** for individual analysts and quantitative developers. Its useful output is a short review note with assumptions, a worked check, possible explanations, missing evidence and the next test. Keep the editable Markdown and a small Python client. Leave capital calculation, sign-off and shared deployment outside the first release.

**Start with two review tasks.** Use Rates to diagnose a P&L sign error and Cross-Asset to challenge a diversification result. They exercise the shared mathematics, desk expertise and portfolio reasoning with numbers a tester can verify. Keep the other four overlays available for review and qualify each independently. If the first two cannot improve a plain model's diagnosis, concentrate on the checked examples before investing in more automation.

## What breaks, in priority order

| Priority | Evidence at the reviewed commit | Required outcome |
| --- | --- | --- |
| Blocker · startup | [Path defaults and loader](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/var_specialist_agent.py#L119-L159) look for `core/core/base_system_prompt.md` and `core/asset_class/`. All six fixed modes fail on construction. Auto fails on the first question. Correcting just the base path silently gives **0/6** specialists their overlay. Correcting both gives **6/6**. | Load the base and exactly one selected resource. Missing, empty or unreadable content must stop the request and identify the file. Test from outside the checkout. |
| Blocker · provider | [Model and request](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/var_specialist_agent.py#L119-L184) fail independently of the paths. A clean install resolved `anthropic==2.25.0`. With both paths supplied and network access blocked, `Messages.create` raised `TypeError` for `temperature`. Anthropic retired the default `claude-sonnet-4-20250514` on 15 June 2026. See [SDK migration](https://github.com/anthropics/anthropic-sdk-python/blob/main/MIGRATION.md) and [model lifecycle](https://platform.claude.com/docs/en/about-claude/model-deprecations). | Remove the unsupported argument, declare and test the SDK range, expose model selection in the CLI and verify an available model with a separate opt-in smoke test. Update the [second model reference](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/README.md#L145-L161) as well. |
| Blocker · isolation | The [README promises stateless requests](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/README.md#L69-L75) and [shows a global router](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/README.md#L232-L249). The [pool](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/var_specialist_agent.py#L285-L312) retains a conversation per desk. I sent synthetic Credit A, FX B, Credit C requests with a recording stub. C's outbound payload included A's question and answer. This demonstrates a disclosure path if shared. There is no evidence here of a real disclosure. | Create fresh request history for `ask` and `ask_specific`. Cache only immutable prompt content or a client. Reserve history for explicitly owned conversations. Test interleaved callers, repeat calls and exceptions. Withdraw the shared example until that passes. |
| Blocker · content | [The base](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/base_system_prompt.md#L7-L42) mixes P&L and loss tails. [Rates](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/asset_class/rates_var_specialist.md#L25-L45) can reverse the sign of a yield shock. [Cross-asset](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/asset_class/cross_asset_var_specialist.md#L73-L90) supplies an incorrect IMA aggregation rule. These defects also affect direct copy-and-paste users. | Resolve the [worked counterexamples and Basel discrepancies](prompt-review.md) before endorsing any affected prompt. Remove claims without an owner or source from the shipped prompts. |
| High · session integrity | [Agent construction](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/var_specialist_agent.py#L211-L265) overwrites caller configuration. A Rates setting supplied only through `AgentConfig` becomes Auto. Creating an FX specialist changes the shared config of an earlier Credit specialist. A routed Commodities session reports the Cross-Asset prompt when inspected. A simulated timeout left the failed FX question in the next Credit request and kept the FX route. | Copy configuration, document override precedence, inspect the actual prompt sent and commit route and history only after a successful first turn. Preserve the intentional session lock and reset. |
| High · incomplete answers | [The adapter](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/var_specialist_agent.py#L166-L184) returns only the first text block. In synthetic responses a second block vanished, a truncated answer looked complete, and empty content raised `IndexError`. [The CLI](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/var_specialist_agent.py#L330-L373) has no provider error handling. | Check [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons), collect all text, distinguish refusal and truncation, and give actionable errors for missing credentials, unsupported models, rate limits and timeouts. Bound history and avoid printing request bodies. |

## Why I would make routing a suggestion

The three routing assertions in [AGENTS.md](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/AGENTS.md#L48-L56) pass. The [README's gas example](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/README.md#L72-L75) routes to Rates because `cap` matches “capture”, tying `samuelson`. [The scorer](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/core/var_specialist_agent.py#L59-L112) resolves ties by insertion order. In an auto conversation that choice lasts until reset.

| Offline check | Current code | Word-boundary experiment |
| --- | ---: | ---: |
| Expected specialist on 30 selected questions | 18/30 | 20/30 |
| Own keyword assigned to its listed desk in “How do I model … risk?” | 101/103 | 102/103 |
| Same test with “capture” | 37/103 | 102/103 |
| Routes changed by that one verb | 64/103 | 0/103 |

The [replay](replay.py) contains five hand-labelled questions per specialist, including difficult cases chosen after reading the code. These results measure known failure modes. They cannot estimate production accuracy or answer quality. The experiment only changes match boundaries, preserving the two stems and tie order. It leaves “FX swap”, “variance swap” and “credit default swap” going to Rates.

Default to explicit selection in the first release. For auto, show the proposed desk and matched phrases **before** sending. Prefer complete product phrases over generic words, recognise joint portfolio questions, and distinguish no match from an intentional Cross-Asset choice. Let the user override a tie and keep the chosen desk until reset. Test paraphrases that were held back during development.

## What the first user should experience

A rates analyst runs an offline example before configuring a provider. The example says *“Our bond's positive DV01 is USD 25,000 per bp. The curve rose 8 bp and the linear report shows a USD 200,000 gain. What should I check?”*

A useful review gives **−USD 200,000** first-order P&L under the stated convention, asks whether the report displays loss or P&L, checks bump units and shock direction, then proposes a one-basis-point reprice. It distinguishes a scenario result from a VaR estimate and requests the horizon and distribution if VaR is required. This is the proposed standard for an answer.

The user should then be able to inspect the composed Markdown, optionally send a synthetic question, and see the chosen desk, prompt revision, model and completion status. Explain that chat transmits the composed prompt, question and conversation context to the configured provider. The [customisation guidance](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/README.md#L276-L285) currently encourages adding bank details. Keep local overrides out of version control, make the data boundary clear and use synthetic inputs throughout public examples.

**A safe preview on this commit.** From the repository root, the existing configuration overrides let a reviewer inspect a prompt locally. This bypasses both bad defaults. It sends nothing and makes no claim about the correctness of the content.

```bash
python3 -B - <<'PY'
from pathlib import Path
from core.var_specialist_agent import AgentConfig, AssetClass, compose_system_prompt

config = AgentConfig(base_prompt_path=Path("core/base_system_prompt.md"),
                     overlay_dir=Path("asset_class"))
prompt = compose_system_prompt(AssetClass.RATES, config)
assert "# Rates VaR Specialist" in prompt
print(prompt)
PY
```

## Suggested work in merge order

| Change | Acceptance check |
| --- | --- |
| 1. Repair the first run and add offline CI | Cover both path errors, all six overlays, file failures and CLI help. Tests should fail on the reviewed commit. Run on Python 3.11 and the newest supported version. Start with the standard library. Mark the current limitations prominently in the README. |
| 2. Fix the provider call and isolate conversations | Remove `temperature`, replace the retired default and apply the isolation and failure checks above. Test the real SDK signature offline as well as simulated responses. Each one-shot payload must contain only that request. Keep provider calls and secrets out of pull-request tests. |
| 3. Qualify the prompts | Start with the shared base, Rates and Cross-Asset. Resolve or remove the remaining [desk findings](prompt-review.md) before advertising each specialist. Record the source, convention, examples and reviewer for changed claims. |
| 4. Make the distribution usable | Add `pyproject.toml`, a `var_specialists` package, packaged Markdown, a console entry point and a single optional Anthropic dependency for chat. Build a wheel and source distribution, install in an empty environment outside the checkout, and test listing, routing, prompt inspection and a stubbed chat. Keep one canonical copy of each Markdown file and support local path overrides. |
| 5. Run a small practitioner pilot | Include synthetic cases and a scoring rubric in the repository, compare answers blindly, and have a second analyst follow the README from a fresh install. Record failures and the tested model, SDK and prompt revision in release notes. |

### How to decide whether a specialist earns its place

The [eight synthetic cases](pilot.csv) cover a numerical check, a bad premise, missing inputs and a desk-specific failure for each of the two proposed desks. Send **only the `question` column** to a fresh session for each run. Force the listed desk for the specialist run to isolate answer quality from routing. Keep the remaining columns for scoring.

Compare the same model with the question alone, with the shared base, and with the base plus overlay. Keep settings fixed and shuffle the outputs for a reviewer who cannot see which prompt was used. That gives 24 answers before repeats. These cases have been checked arithmetically. The model comparison has yet to run.

Give one point each for the right conclusion, the reasoning or calculation and an actionable next check. Accept equivalent answers. Compare scores case by case. A material failure overrides the score. Record ties and losses. Reject any material sign, unit, tail or regulatory error in the candidate. Require more wins than losses against each baseline, then repeat on unseen paraphrases. Treat this small pilot as a decision to continue testing. If the overlay adds no value, retain the worked cases and leave the specialist out of the release.

Before a tag, require a clean installation, green offline checks, a separately approved synthetic provider smoke test if chat ships, and release notes describing limitations and how to disable chat or revert to a tested version. I would distribute the first tested wheel as a GitHub prerelease and decide on PyPI after installation feedback. Defer MCP, retrieval, additional providers, a web service and a calculation engine until a repeated user task justifies them.

## Evidence and limits

- The [public repository](https://github.com/tomanizer/var-specialists) and checkout matched on `main` at review time. Two commits, MIT licence, 13 tracked files, no tags, GitHub releases, open issues, open PRs or workflow runs on the reviewed commit. No CI configuration was tracked.
- Reproduced the CLI failures on a clean `git archive` with Python 3.11.14 and 3.14.6. Both gave identical offline replay results without the SDK. In a fresh Python 3.14.6 environment, the documented dependency installed and `pip check` passed. `pip install --dry-run .` found no package metadata and `unittest discover` found zero tests. `--help` is treated as an invalid asset class. The [README](https://github.com/tomanizer/var-specialists/blob/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/README.md#L79-L228) devotes 150 lines to editor setup, uses a placeholder clone URL and claims a missing Copilot file. Lead with one working example and move editor notes to contributor documentation.
- [pip-audit](https://github.com/pypa/pip-audit) reported no known vulnerabilities in the 16 resolved packages from that install. This snapshot can change because the dependency is unpinned. A limited credential-pattern check over both commits found no matches. Neither check establishes the safety of sharing conversations.
- Read the Python module, all seven prompts and supporting files. This was a technical review with selected primary-source checks. There was no paid inference, customer data, end-user study, legal opinion or regulatory validation.
- From the repository root, run `python3 -B docs/audits/2026-12-29/replay.py`. It prints observations without a key or provider call. It skips SDK inspection if unavailable. A zero exit code means the replay completed. Read the reported failures separately. The word-boundary experiment stays in the replay. No application code or prompt was changed.
