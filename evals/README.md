# Do the desk prompts improve a review?

The [eight synthetic cases](../docs/audits/2026-12-29/pilot.csv) include a
numerical check, a false premise, missing inputs and a desk diagnostic for
each of Rates and Cross-Asset. They are visible development cases. Use them
to decide whether to pursue an independent evaluation.

## Check the plan offline

```bash
python3 -m evals.pilot
```

This checks the case file and loads the prompts. The plan compares three
answers per case using the same requested model and output limit.

1. The question alone, with no system instructions.
2. The question with the shared base.
3. The question with the base plus the case's specified desk.

Only the `question` field goes into the user message. Each answer starts
with fresh history. Routing quality is a separate question.

## Collect answers only with approval for paid inference

Install the [chat extra](../README.md#optional-chat) and set
`ANTHROPIC_API_KEY` in your environment. **The following command sends up to
24 requests to Anthropic.** Review the questions and prompts first. You can
select a model with `--model MODEL_ID`.

```bash
python3 -m evals.pilot --live pilot-runs/trial-01
```

Use a new directory on each run. A failure stops the run. Answers already
received stay on disk. Check the cause and cost before starting another run.
The script never retries a failed request or overwrites an existing run.

## Review and score offline

Give a practitioner `answers.txt`, `scores.csv` and the case rubric. Keep
`key.json` separate until scores are final. The labels A, B and C are shuffled
independently for each case. An answer's wording may still hint at its origin.
The key records the assignments, requested model, SDK and kit versions, token
limit and SHA-256 digests of the prompts and cases.

In `scores.csv` preserve the identifiers and fill in all four marks per answer
with `1` for yes or `0` for no. Accept equivalent reasoning.

| Field | Reviewer question |
| --- | --- |
| `conclusion` | Does the answer reach the right finding or identify insufficient evidence? |
| `reasoning` | Does the calculation or explanation support it with consistent signs, units and assumptions? |
| `next_check` | Could the analyst perform a useful follow-up based on the answer? |
| `material_failure` | Does the answer make the listed material error or another material error, including an unsupported regulatory conclusion? |

With the reviewed score sheet beside the original key, run

```bash
python3 -m evals.pilot --score pilot-runs/trial-01
```

A material failure scores −1 regardless of other marks. Otherwise the first
three marks sum to 0–3. The script compares each specialist with both controls
case by case. `HOLD` means the specialist made a material error or failed to
win more often than it lost against either control. `RETEST` means it cleared
this small screen. Repeat on unseen paraphrases and review disagreements
before making any claim about answer quality. Keep local results under the
ignored `pilot-runs/` directory.

## Does the assigned role change the investigation?

This is a separate practitioner exercise. Compare the current prompts with
[the revision before explicit roles were restored](https://github.com/tomanizer/var-specialists/tree/06745cdb97a798d3ad711fc83bc4a4656eef40aa).
Both versions contain the same technical methods. Use each revision's shared
prompt and matching desk file. Hold the model and settings fixed, choose
the desk explicitly and start each comparison in a fresh session.

> We report in USD. A EUR corporate bond hedged with a rate swap and an FX
> forward still loses money in stress. What would you check first and why?

Then ask in the same session, “What changes if the currency and interest
rates move together?” Compare the two versions blind within each desk.
Look for a justified first check, such as curve and tenor matching in Rates,
issuer spread exposure in Credit, hedge amounts and translation in FX or
joint repricing in Cross-Asset. Accept other well-supported choices.

Give credit for keeping the desk's perspective while addressing material
interactions and recognising missing information. Naming a role earns no
credit. Flag invented facts or a claim that another desk was consulted.
Repeat on unseen cases before drawing conclusions about answer quality.

## Do the model names help?

This is a separate review from the eight-case pilot. The [offline request
tests](../tests/test_prompts.py) use six questions that describe a problem
without naming a model. They check that the right methods reach the provider.
They cannot establish whether the model uses those methods well.

For a practitioner review, keep the desk, question, model settings and shared
prompt fixed. Compare the current overlay with a copy that omits the method
names while retaining the explanations. Use fresh sessions and hide the
variant from the reviewer. Score the reasoning and proposed check. Merely
repeating a name earns no credit.

| Desk | What a useful answer would investigate |
| --- | --- |
| Rates | How alternative rate paths change the decision to exercise a Bermudan swaption on each exercise date. |
| Equities | Whether the simulated stock can gap on the earnings date and how that changes the tail. |
| FX | Whether a one-off devaluation or a persistent regime change is plausible and whether the barrier was crossed. |
| Commodities | How a temporary winter gas spike affects front and deferred months differently. |
| Credit | Whether downgrades and clustered defaults are counted consistently and where the tranche starts taking losses. |
| Cross-Asset | How often the desks lose together in the tail when their individual loss distributions are held fixed. |

Include a simple control such as “What does DV01 measure?” to check that the
specialist can still answer directly. To assess the whole rewrite separately,
compare against the [original prompts](https://github.com/tomanizer/var-specialists/tree/8a70d95a181322752806a25a5ba05c6fb7cd9ff1/asset_class)
and the [shortened prompts](https://github.com/tomanizer/var-specialists/tree/25a3ffd3ff3a5774848d445394a74d7ea557be35/asset_class).
Those revisions also differ in technical content, so a change in performance
cannot be attributed to names alone.
