"""Rescore archived and current predictions on their shared frozen examples."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.evaluate_tinker_checkpoint import load_rows, score_row, stratum, summarize


def load_predictions(path: Path, model: str) -> dict[str, dict]:
    selected = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if item.get("model") != model:
                continue
            example_id = item["example_id"]
            if example_id in selected:
                raise ValueError(f"Duplicate prediction for {model}: {example_id}")
            selected[example_id] = item
    if not selected:
        raise ValueError(f"No predictions found for model {model!r} in {path}")
    return selected


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--old-predictions", type=Path, required=True)
    parser.add_argument("--old-model", required=True)
    parser.add_argument("--new-predictions", type=Path, required=True)
    parser.add_argument("--new-model", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    suite = load_rows(args.suite)
    suite_by_id = {row["example_id"]: row for row in suite}
    old = load_predictions(args.old_predictions, args.old_model)
    new = load_predictions(args.new_predictions, args.new_model)
    shared_ids = set(suite_by_id) & set(old) & set(new)
    matched_suite = [row for row in suite if row["example_id"] in shared_ids]
    if not matched_suite:
        raise ValueError("No shared frozen examples exist across both prediction files")

    rescored = []
    labels = (("previous_repaired_step200", old), ("review_repair_step400", new))
    for label, predictions in labels:
        for row in matched_suite:
            source = predictions[row["example_id"]]
            prediction = source.get("prediction", "")
            rescored.append(
                {
                    **source,
                    "model": label,
                    "expected": row["messages"][2]["content"],
                    "stratum": stratum(row),
                    "scores": score_row(row, prediction),
                }
            )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "predictions.jsonl").open(
        "w", encoding="utf-8", newline="\n"
    ) as handle:
        for item in rescored:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    summary = summarize(rescored, matched_suite)
    summary["comparison_scope"] = {
        "shared_records": len(matched_suite),
        "full_frozen_records": len(suite),
        "excluded_without_archived_prediction": len(suite) - len(matched_suite),
    }
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
