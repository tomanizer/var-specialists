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
