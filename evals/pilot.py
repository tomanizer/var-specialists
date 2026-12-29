"""Blind comparison on synthetic review questions. Offline unless --live is explicit."""

import argparse
import csv
import json
import sys
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from random import SystemRandom

from core import __version__
from core.provider import DEFAULT_MODEL, ProviderError, call_claude, require_api_key
from core.var_specialist_agent import AgentConfig, AssetClass, compose_system_prompt, load_prompt

CASES = Path(__file__).resolve().parents[1] / "docs/audits/2026-12-29/pilot.csv"
DESKS = (AssetClass.RATES, AssetClass.CROSS_ASSET)
ARMS = ("plain", "base", "specialist")
FIELDS = ["case", "label", "conclusion", "reasoning", "next_check", "material_failure"]


def read_cases() -> dict[str, dict[str, str]]:
    with CASES.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    cases = {row["id"]: row for row in rows}
    if len(cases) != 8 or len(rows) != len(cases) or any(not all(row.values()) for row in rows):
        raise ValueError("Expected eight complete, uniquely labelled cases.")
    for desk in DESKS:
        kinds = [row["case_type"] for row in rows if row["desk"] == desk]
        if set(kinds) != {"numerical", "bad_premise", "missing_inputs", "desk_diagnostic"}:
            raise ValueError(f"Incomplete coverage for {desk}.")
    return cases


def collect(
    path: Path, cases: dict[str, dict[str, str]], prompts: dict[str, str], config: AgentConfig
) -> None:
    require_api_key()
    rng = SystemRandom()
    assignments = {case: dict(zip("ABC", rng.sample(ARMS, 3), strict=True)) for case in cases}
    key = {
        "version": __version__,
        "model": config.model,
        "max_tokens": config.max_tokens,
        "sdk": version("anthropic"),
        "cases_sha256": sha256(CASES.read_bytes()).hexdigest(),
        "prompts_sha256": {
            name: sha256(text.encode()).hexdigest() for name, text in prompts.items()
        },
        "assignments": assignments,
    }
    path.mkdir(mode=0o700, parents=True, exist_ok=False)
    (path / "key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    print(f"Sending 24 billable requests to Anthropic using {config.model}.", file=sys.stderr)
    with (
        (path / "answers.txt").open("x", encoding="utf-8") as answers,
        (path / "scores.csv").open("x", encoding="utf-8", newline="") as sheet,
    ):
        writer = csv.writer(sheet)
        writer.writerow(FIELDS)
        for case, row in cases.items():
            question = row["question"]
            print(case, question, sep="\n", file=answers)
            for label, arm in assignments[case].items():
                prompt = prompts[row["desk"] if arm == "specialist" else arm]
                reply = call_claude(
                    messages=[{"role": "user", "content": question}],
                    system=prompt,
                    model=config.model,
                    max_tokens=config.max_tokens,
                )
                print(f"\n{case} / {label}\n{reply}\n", file=answers, flush=True)
                writer.writerow([case, label, "", "", "", ""])
                sheet.flush()


def score(path: Path, cases: dict[str, dict[str, str]]) -> None:
    key = json.loads((path / "key.json").read_text(encoding="utf-8"))
    if key["cases_sha256"] != sha256(CASES.read_bytes()).hexdigest():
        raise ValueError("Use the same case file that generated these answers.")
    results: dict[str, dict[str, int]] = {case: {} for case in cases}
    with (path / "scores.csv").open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        if next(reader, None) != FIELDS:
            raise ValueError("The score sheet header has changed.")
        for case, label, *marks in reader:
            if len(marks) != 4 or set(marks) - {"0", "1"}:
                raise ValueError(f"Enter four binary scores for {case} / {label}.")
            arm = key["assignments"][case][label]
            if arm in results[case]:
                raise ValueError(f"Duplicate score for {case} / {label}.")
            results[case][arm] = -1 if marks[-1] == "1" else sum(map(int, marks[:3]))
    if any(set(scores) != set(ARMS) for scores in results.values()):
        raise ValueError("Incomplete pilot. All 24 scores are required.")
    for desk in DESKS:
        rows = {case: results[case] for case, row in cases.items() if row["desk"] == desk}
        failures = [case for case, row in rows.items() if row["specialist"] < 0]
        proceed = not failures
        for arm in ("plain", "base"):
            diffs = [row["specialist"] - row[arm] for row in rows.values()]
            wins = sum(d > 0 for d in diffs)
            losses = sum(d < 0 for d in diffs)
            proceed &= wins > losses
            print(f"{desk} vs {arm} · wins={wins} losses={losses} ties={diffs.count(0)}")
        print(f"{desk}: {'RETEST' if proceed else 'HOLD'} · material failures={failures}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--live", type=Path, metavar="NEW_DIR", help="send 24 paid requests")
    action.add_argument("--score", type=Path, metavar="DIR", help="read a completed score sheet")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args(argv)
    try:
        cases = read_cases()
        if args.score:
            score(args.score, cases)
        else:
            config = AgentConfig(model=args.model)
            prompts = {"plain": "", "base": load_prompt(config.base_prompt_path)}
            prompts.update({desk.value: compose_system_prompt(desk, config) for desk in DESKS})
            if args.live:
                collect(args.live, cases, prompts, config)
            else:
                print(f"Offline · {len(cases)} cases × 3 variants = 24 answers planned. No calls.")
                for case, row in cases.items():
                    print(f"{case} · {row['desk']} · {row['case_type']}")
        return 0
    except PackageNotFoundError:
        print("Install the chat extra with python -m pip install '.[chat]'.", file=sys.stderr)
    except (OSError, ValueError, KeyError, csv.Error, ProviderError) as exc:
        print(f"Pilot failed: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
