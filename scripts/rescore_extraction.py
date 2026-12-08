"""Rescore saved claim-extraction predictions with boundary-tolerant matching.

Local only: reads the per-model prediction files written by
evaluate_all_models.py and never calls Tinker.

    .\\.venv\\Scripts\\python.exe scripts\\rescore_extraction.py \\
        --results runs\\eval-all-models-20261207
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.claim_matching import aggregate, soft_match
from scripts.evaluate_tinker_checkpoint import expected_output, user_input

SUITES = ("human_frozen", "human_span_prompt", "matched_development", "historical_benchmark")
# Frozen gold that contradicts the rubric: advice steps and bare list numbers
# were accepted as claims. Documented in CLAIM_EXTRACTION_REPAIR_PLAN.md.
# Scores are reported with and without it; the frozen suite is not edited.
RUBRIC_INCONSISTENT = {"factcheck_bench-eval-152-claim_extraction"}


def load_suites(manifest: dict) -> dict[str, list[dict]]:
    from scripts.evaluate_all_models import task_suites

    suites = task_suites()
    for name, rows in suites.items():
        digest = hashlib.sha256(
            json.dumps(rows, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()
        if digest != manifest["task_suites"][name]["sha256"]:
            raise SystemExit(f"Suite {name} no longer matches the recorded hash")
    return suites


def predicted_claims(prediction: str | None) -> tuple[list[str], bool]:
    try:
        value = json.loads(prediction or "")
    except json.JSONDecodeError:
        return [], False
    items = value.get("claims") if isinstance(value, dict) else None
    if not isinstance(items, list):
        return [], False
    texts = [
        item["claim_text"] for item in items
        if isinstance(item, dict) and isinstance(item.get("claim_text"), str) and item["claim_text"].strip()
    ]
    return texts, True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "runs/eval-all-models-20261207")
    args = parser.parse_args()
    manifest = json.loads((args.results / "manifest.json").read_text(encoding="utf-8"))
    suites = load_suites(manifest)
    models = list(manifest["available"])
    rows_out = []
    for suite, excluded in [(name, False) for name in SUITES] + [
        ("human_frozen", True), ("human_span_prompt", True),
    ]:
        gold_rows = {row["example_id"]: row for row in suites[suite] if row["task"] == "claim_extraction"}
        for model in models:
            path = args.results / f"{suite}-{model}.json"
            if not path.exists():
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            results, by_source, parse_ok = [], defaultdict(list), 0
            negatives = negatives_ok = 0
            for prediction in data["predictions"]:
                row = gold_rows.get(prediction["example_id"])
                if row is None or (excluded and row["example_id"] in RUBRIC_INCONSISTENT):
                    continue
                gold = [c["claim_text"] for c in expected_output(row)["claims"]]
                claims, ok = predicted_claims(prediction.get("prediction"))
                parse_ok += ok
                result = soft_match(gold, claims, user_input(row))
                results.append(result)
                source = row["example_id"].split("-")[0]
                by_source[source].append(result)
                if not gold:
                    negatives += 1
                    negatives_ok += ok and not claims
            summary = aggregate(results)
            out = {
                "model": model, "suite": suite + ("_rubric_clean" if excluded else ""), "cases": len(results),
                "valid_schema": parse_ok,
                "no_claim_correct": f"{negatives_ok}/{negatives}",
                **{k: summary[k] for k in (
                    "content_precision", "content_recall", "content_f1", "granularity",
                    "merged_predictions", "gold_claims", "predicted_claims",
                )},
            }
            for source, source_results in sorted(by_source.items()):
                out[f"f1_{source}"] = aggregate(source_results)["content_f1"]
            rows_out.append(out)
    fields = sorted({key for row in rows_out for key in row}, key=lambda k: (
        list(rows_out[0]).index(k) if k in rows_out[0] else 99, k,
    ))
    target = args.results / "extraction-content-scores.csv"
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows_out:
            writer.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
    print(f"Wrote {len(rows_out)} rows to {target}")


if __name__ == "__main__":
    main()
