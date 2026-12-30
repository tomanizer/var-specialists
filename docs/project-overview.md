# VaR Specialists

**Project overview · Local alpha 0.1.0a1 · 29 December 2026**

Two trading desks each report a 99% Value at Risk (VaR) of zero. The combined
portfolio reports 100. Has the risk engine made a mistake?

**VaR Specialists helps a market risk analyst or quantitative developer work
out what to check next.** In this case, all three figures can be correct.
The decisive evidence is which dates produced the losses. The worked example
below shows why.

The kit provides editable review instructions, two offline examples and
optional chat with Claude. A useful answer identifies the discrepancy, shows
the calculation or missing assumption and proposes a test with an expected
outcome. The analyst runs that test in their own systems. The software has
no direct connection to positions, market feeds or a pricing engine.

## Why specialise by desk?

A rates analyst might check the direction of a yield shock. A portfolio
analyst might check whether two desks used the same scenario dates. Both
need consistent definitions of loss and confidence, but each needs a
different first question.

The project puts shared conventions in [one Markdown file](../core/base_system_prompt.md)
and desk-specific methods and questions in [six specialist files](../asset_class/). A
specialist is a set of instructions for the same underlying language model.
Each request uses **one desk**. There is no separate training, panel of
agents or automatic search of bank policy.

**The role guides what to investigate first.** Each specialist works as a
senior quantitative risk analyst. For a foreign bond that loses money despite
a hedge, Rates might start with the curve and tenor exposures, Credit with
the issuer spread and FX with the translation into reporting currency.
On follow-ups the specialist keeps its perspective, explains material links
to other desks and identifies any expertise or evidence it still needs.

**Model names have a job inside each prompt.** The router sees a question
about a single stock gapping on earnings and selects Equities. Even if the
analyst names no model, the [Equities prompt](../asset_class/equities_var_specialist.md)
invites a comparison of continuous price moves, Heston stochastic volatility
and Merton jumps. A useful review might ask whether the simulation puts
the gap on the scheduled event date. In [Cross-Asset](../asset_class/cross_asset_var_specialist.md),
Merton points to a different question about leverage, equity and credit.

The hypothesis is that these prompts help a model recognise the relevant
mechanism and suggest a better check. The [request tests](../tests/test_prompts.py)
verify which instructions reach the provider. Assessing the answers requires
a separate [practitioner comparison](../evals/README.md).

| Desk | Typical review question | Maturity |
| --- | --- | --- |
| [Rates](../asset_class/rates_var_specialist.md) | Could offsetting sensitivities conceal a loss when the yield curve twists? | Pilot |
| [Cross-Asset](../asset_class/cross_asset_var_specialist.md) | Were the desk losses added on the same dates before ranking them? | Pilot |
| [Equities](../asset_class/equities_var_specialist.md) | Does a factor model leave out company-specific risk? | Experimental |
| [FX](../asset_class/fx_var_specialist.md) | Did the report invert an exchange rate or count currency translation twice? | Experimental |
| [Commodities](../asset_class/commodities_var_specialist.md) | Were the two legs of a spread converted to the same physical units? | Experimental |
| [Credit](../asset_class/credit_var_specialist.md) | What loss could a sudden default add to ordinary spread movements? | Experimental |

## How a review works

1. **Describe a synthetic case.** Supply the reported result, the convention
   used and the part that looks suspicious. Choose a desk or inspect the
   [keyword suggestion](../core/routing.py). The command line asks you to choose
   if the first question ties or has no match. Python callers can inspect
   `explain_route` before accepting the Cross-Asset fallback.
2. **Inspect the instructions.** The [Python client](../core/var_specialist_agent.py)
   joins the shared prompt to the selected desk file. You can read the exact
   text, try routing and open the examples locally without an account.
3. **Optionally ask Claude.** Chat sends the instructions, question and
   earlier session messages to the configured Anthropic endpoint. Requests
   can cost money. Keep private data and proprietary instructions out.
   `VarSpecialistAgent` remembers the desk after the first successful answer
   until reset. `VarAgentRouter` starts fresh for each request.
4. **Check the proposed explanation.** Reprice a trade, reconcile a scenario
   or request a missing input. The client rejects incomplete replies. It
   cannot tell whether a complete answer is true.

## The review methodology

Start with the sign, units, currency and time horizon. Define loss as the
negative of profit and loss (P&L). At 99% confidence, VaR is the smallest loss
threshold covering at least 99% of the distribution. Expected Shortfall (ES)
is the average loss in the worst 1%, including exactly the weight needed at
the cutoff. This distinction matters when many scenarios have the same loss.
See [Acerbi and Tasche on discrete losses](https://arxiv.org/abs/cond-mat/0104295).

The next check depends on how the estimate was produced.

| Method | What to challenge |
| --- | --- |
| Parametric VaR | Are exposures and volatility in compatible units? Does a linear approximation hold for the options in the book? |
| Historical simulation | Were past market moves applied to current positions on common dates? Which scenarios determine the cutoff? |
| Filtered historical simulation | Did the volatility estimate use only information available at the time? Were related shocks kept together? |
| Monte Carlo | Does the simulation preserve dependence? Does the tail estimate stabilise with more paths and independent runs? |
| Backtesting | Does each forecast line up with the subsequent P&L over the same horizon? Do exceptions cluster? |

For a regulatory question, the prompts ask for the jurisdiction, reporting
date and applicable approach. The Basel references are starting points.
Leave questions of applicability and formal sign-off to a qualified reviewer.

## Three examples of useful answers

These are **worked expectations**, independent of any live model response.

### 1. A reported gain has the wrong sign

A bond has a positive DV01 of USD 25,000 per basis point. Here DV01 means
the approximate loss if yield rises one basis point, or 0.01 percentage
point. The yield rose 8 basis points. The report shows a gain of USD 200,000.

First-order P&L is **−25,000 × 8 = −USD 200,000**. A positive figure
could be correct in a loss column. Reprice at +1 basis point with everything
else fixed. Expect a price change near −USD 25,000. If that agrees, inspect
the report's sign convention and the direction of the recorded shock.
See the [Rates example](../core/examples/rates.md) and
[CME's DV01 calculation](https://www.cmegroup.com/trading/interest-rates/files/Calculating_the_Dollar_Value_of_a_Basis_Point.pdf).

### 2. Both desks report zero VaR, yet the portfolio reports 100

Take 500 equally likely dates. A loses 100 on dates 1–3 and B loses 100 on
dates 4–6. All other losses are zero. Add the two losses on each date, then
sort. Under the inverse empirical distribution convention, 99% VaR is the
495th smallest loss and 99% ES averages the five worst losses.

| Position | Dates with a loss | Loss on those dates | 99% VaR | 99% ES |
| --- | ---: | ---: | ---: | ---: |
| Desk A | 3 | 100 | 0 | 60 |
| Desk B | 3 | 100 | 0 | 60 |
| Portfolio with losses on different dates | 6 | 100 | 100 | 100 |
| Portfolio if both desks lose on the same three dates | 3 | 200 | 0 | 120 |

Each desk loses money on 0.6% of dates. Its five worst losses are 100, 100,
100, 0 and 0, averaging 60. With losses on different dates the portfolio
loses on 1.2% of dates. Only 494 zeros remain, so the 495th loss is 100.
The VaR diversification benefit is **0 + 0 − 100 = −100**.

Now move B's losses to dates 1–3. Both desks keep their standalone figures.
The portfolio loses 200 on just three dates. **VaR falls to zero while ES
rises to 120** because the five worst losses are 200, 200, 200, 0 and 0. Check
scenario identifiers and weights before changing the aggregation code.
Sorting each desk independently would make the first portfolio look like
the second. [Cross-Asset walkthrough](../core/examples/cross_asset.md)

### 3. Can a sensitivity alone tell us VaR?

A swap book has DV01 of USD 40,000 per basis point. What is its one-day 99%
VaR? DV01 tells us how the book responds to a small parallel move. It says
nothing about the likelihood of that move. Ask for a distribution of daily
yield changes and exposures by maturity. Even a simplified zero-mean normal
model with parallel moves requires daily yield volatility. [Pilot case R3](audits/2026-12-29/pilot.csv)

## Benefits, limitations and alternatives

**Reviewers can compare and improve the instructions.** A team can share
a set of questions and change one desk's checks without rewriting the rest.
After a successful chat request, the command line prints the requested
model and a prompt fingerprint. A reviewer can compare this fingerprint
with a saved version of the instructions.

**Consistent instructions cannot guarantee a correct answer.** Keywords
can select the wrong desk. The model may give different answers on repeat
runs, invent a citation or overlook an exposure. A mistake in the shared
prompt can affect every specialist.

| If the main need is… | Consider… | Trade-off |
| --- | --- | --- |
| An occasional explanation | A general-purpose model with the question alone | Less setup. Each user must supply the relevant conventions. |
| A repeatable desk procedure | A written checklist and worked cases | Predictable, usable offline and easy to review. The analyst adapts it to unusual cases. |
| A reproducible number | A tested notebook or risk engine with controlled inputs | Can calculate and replay the result. Requires data, implementation and validation. |
| A bank-specific policy answer | Search over approved, dated documents with source citations | Can surface local rules. Requires document ownership, permissions and updates. |
| A material decision or sign-off | Independent quantitative or regulatory review | Provides accountable judgement and access to underlying evidence. Requires specialist time. |

## What would justify further investment?

At `8fb3e1a`, 51 offline tests passed on Python 3.11–3.15. Seven SDK checks
used a simulated transport. The router matched all 30 selected development
questions, up from 18 in the [original audit](audits/2026-12-29/README.md).
These results cover software behaviour and known examples. **Whether the
desk prompts improve live answers remains untested.**

The [planned blind comparison](../evals/README.md) uses eight synthetic cases
and the same model in three conditions. Compare the question alone, the
shared prompt and the shared prompt plus the specified desk. A practitioner
scores the 24 shuffled answers for conclusion, reasoning and next check.
A material error overrides the score.

For each desk, require no material errors and more wins than losses against
each baseline before repeating on unseen questions. If the shared prompt
performs just as well, simplify to that prompt and keep the worked cases.
If most useful checks are repeatable calculations, implement those checks
in tested code. Expand the desk library only where the comparisons justify it.

## Try it offline

From the repository root with Python 3.11 or later, run

```bash
python3 core/var_specialist_agent.py rates --example
python3 core/var_specialist_agent.py cross_asset --example
python3 core/var_specialist_agent.py --route "What is DV01 for a swap book?"
python3 core/var_specialist_agent.py rates --show-prompt
python3 -m evals.pilot
```

The last command checks the comparison plan locally. See the
[README](../README.md) for installation and [alpha notes](alpha.md) for
the release checks.
