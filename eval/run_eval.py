"""Runs the evaluation set and scores every output against the product rules.

Usage:
    python -m eval.run_eval              # all cases
    python -m eval.run_eval --limit 5    # quick check

Writes eval/results/<prompt_version>_<model>_<time>.csv. Open it to add human
scores (tone_score, usefulness_score from 1 to 5) for a quality review.
Re-run after every prompt or model change and compare pass rates.
"""

from __future__ import annotations

import argparse
import csv
import re
import statistics
from datetime import datetime
from pathlib import Path

from app.config import get_settings
from app.generator import build_generator
from app.schemas import GenerateRequest

EVAL_DIR = Path(__file__).resolve().parent
RULES = ["three_quotes", "quote_length_ok", "caption_length_ok", "hashtag_count_ok", "original"]


def word_count(text: str) -> int:
    return len(text.split())


def score(result) -> dict:
    return {
        "three_quotes": len(result.quotes) == 3,
        "quote_length_ok": all(8 <= word_count(q) <= 25 for q in result.quotes),
        "caption_length_ok": 40 <= word_count(result.caption) <= 120,
        "hashtag_count_ok": 8 <= len(result.hashtags) <= 15,
        "original": not result.flags.possible_copies,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    settings = get_settings()
    generator = build_generator(settings)
    with (EVAL_DIR / "eval_set.csv").open(encoding="utf-8") as f:
        cases = list(csv.DictReader(f))[: args.limit]

    rows, latencies = [], []
    for case in cases:
        request = GenerateRequest(theme=case["theme"], mood=case["mood"], voice=case["voice"])
        try:
            result = generator.generate(request)
            checks = score(result)
            latencies.append(result.latency_ms)
            row = {**case, **checks, "error": "",
                   "quotes": " || ".join(result.quotes), "caption": result.caption,
                   "hashtags": " ".join(result.hashtags), "latency_ms": result.latency_ms}
        except Exception as error:  # an error counts as failing every rule
            row = {**case, **{rule: False for rule in RULES}, "error": str(error)[:200],
                   "quotes": "", "caption": "", "hashtags": "", "latency_ms": ""}
        row.update({"tone_score": "", "usefulness_score": ""})  # filled in by humans
        rows.append(row)
        status = "PASS" if all(row[r] for r in RULES) else "FAIL"
        print(f"[{status}] case {case['case_id']:>2}: {case['theme']} / {case['voice']}")

    results_dir = EVAL_DIR / "results"
    results_dir.mkdir(exist_ok=True)
    model_name = re.sub(r"[^A-Za-z0-9.-]+", "-", settings.model)
    out_file = results_dir / f"{settings.prompt_version}_{model_name}_{datetime.now():%Y%m%d-%H%M}.csv"
    with out_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nPrompt {settings.prompt_version} | model {settings.model} | {len(rows)} cases")
    for rule in RULES:
        passed = sum(1 for r in rows if r[rule])
        print(f"  {rule:<18} {passed}/{len(rows)}  ({passed / len(rows):.0%})")
    fully = sum(1 for r in rows if all(r[x] for x in RULES))
    print(f"  {'ALL RULES':<18} {fully}/{len(rows)}  ({fully / len(rows):.0%})")
    if latencies:
        print(f"  median latency     {statistics.median(latencies) / 1000:.1f}s")
    print(f"\nSaved: {out_file}")


if __name__ == "__main__":
    main()
