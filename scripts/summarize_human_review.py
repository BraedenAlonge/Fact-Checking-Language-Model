"""Validate a Markdown evaluation review and export structured decisions.

This script does not change review judgments or gold labels. It converts the
human-authored ``Mark`` and ``Reason`` fields into auditable JSONL, reports
coverage, and creates the queue that still requires correction/adjudication.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TASK_HEADINGS = {
    "claim extraction": "claim_extraction",
    "search planning": "search_planning",
    "evidence selection": "evidence_selection",
    "claim evaluation": "claim_evaluation",
}
ITEM_HEADING = re.compile(r"^## (\d+)\. (.+?)\s*$")
FIELD = re.compile(r"^(Mark|Reason):\s*(.*?)\s*$", re.IGNORECASE)


@dataclass(frozen=True)
class ReviewEntry:
    index: int
    example_id: str
    task: str
    mark: str
    reason: str


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def normalize_mark(mark: str) -> str:
    normalized = " ".join(mark.casefold().split())
    if normalized == "yes":
        return "accepted"
    if normalized == "no":
        return "change_required"
    if normalized.startswith("unsure"):
        return "adjudication_required"
    raise ValueError(f"Unsupported review mark: {mark!r}")


def parse_review(text: str) -> list[ReviewEntry]:
    entries: list[ReviewEntry] = []
    task: str | None = None
    current: dict | None = None

    def finish() -> None:
        nonlocal current
        if current is None:
            return
        missing = [name for name in ("mark", "reason") if name not in current]
        if missing:
            raise ValueError(
                f"Review item {current['index']} is missing: {', '.join(missing)}"
            )
        decision = normalize_mark(current["mark"])
        if decision != "accepted" and not current["reason"]:
            raise ValueError(
                f"Review item {current['index']} needs a reason for {current['mark']!r}"
            )
        entries.append(ReviewEntry(**current))
        current = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("# ") and not line.startswith("## "):
            heading = line[2:].strip().casefold()
            if heading in TASK_HEADINGS:
                task = TASK_HEADINGS[heading]
            continue

        heading_match = ITEM_HEADING.match(line)
        if heading_match:
            finish()
            if task is None:
                raise ValueError(f"Review item appears before a task heading: {line}")
            current = {
                "index": int(heading_match.group(1)),
                "example_id": heading_match.group(2),
                "task": task,
            }
            continue

        if current is None:
            continue
        field_match = FIELD.match(line)
        if field_match:
            current[field_match.group(1).casefold()] = field_match.group(2).strip()

    finish()
    if not entries:
        raise ValueError("No review entries found")
    return entries


def build_decisions(entries: list[ReviewEntry], suite_rows: list[dict]) -> list[dict]:
    suite_by_id = {row["example_id"]: row for row in suite_rows}
    if len(suite_by_id) != len(suite_rows):
        raise ValueError("The review suite contains duplicate example IDs")

    reviewed_ids = [entry.example_id for entry in entries]
    if len(set(reviewed_ids)) != len(reviewed_ids):
        raise ValueError("The Markdown review contains duplicate example IDs")
    missing = sorted(set(suite_by_id) - set(reviewed_ids))
    extra = sorted(set(reviewed_ids) - set(suite_by_id))
    if missing or extra:
        raise ValueError(
            f"Review/suite ID mismatch; missing={missing[:5]!r}, extra={extra[:5]!r}"
        )

    decisions = []
    for entry in entries:
        row = suite_by_id[entry.example_id]
        if row["task"] != entry.task:
            raise ValueError(
                f"Task mismatch for {entry.example_id}: "
                f"review={entry.task}, suite={row['task']}"
            )
        decisions.append(
            {
                "review_index": entry.index,
                "example_id": entry.example_id,
                "task": entry.task,
                "source_dataset": row.get("source_dataset"),
                "stratum": row.get("stratum"),
                "decision": normalize_mark(entry.mark),
                "reviewer_mark": entry.mark,
                "reason": entry.reason or None,
                "gold_sha256": hashlib.sha256(row["gold"].encode("utf-8")).hexdigest(),
            }
        )
    return decisions


def build_review_records(
    suite_rows: list[dict],
    decisions: list[dict],
    prediction_rows: list[dict],
    model: str,
) -> list[dict]:
    """Join one model's saved predictions and scores to reviewed suite rows."""
    selected_predictions = [row for row in prediction_rows if row.get("model") == model]
    prediction_by_id = {row["example_id"]: row for row in selected_predictions}
    if len(prediction_by_id) != len(selected_predictions):
        raise ValueError(f"Predictions for model {model!r} contain duplicate example IDs")

    decision_by_id = {row["example_id"]: row for row in decisions}
    records = []
    for suite_row in suite_rows:
        example_id = suite_row["example_id"]
        prediction = prediction_by_id.get(example_id)
        decision = decision_by_id[example_id]
        if prediction is not None and prediction["task"] != suite_row["task"]:
            raise ValueError(
                f"Prediction task mismatch for {example_id}: "
                f"prediction={prediction['task']}, suite={suite_row['task']}"
            )
        if prediction is not None and prediction.get("expected") != suite_row["gold"]:
            raise ValueError(f"Saved expected output differs from suite gold for {example_id}")
        records.append(
            {
                **suite_row,
                "evaluated_model": model,
                "prediction_available": prediction is not None,
                "prediction": prediction.get("prediction") if prediction else None,
                "model_error": (
                    prediction.get("error")
                    if prediction
                    else "No saved prediction exists for this sampled example."
                ),
                "automated_scores": prediction.get("scores", {}) if prediction else {},
                "human_review": {
                    "decision": decision["decision"],
                    "reviewer_mark": decision["reviewer_mark"],
                    "reason": decision["reason"],
                    "gold_sha256": decision["gold_sha256"],
                },
            }
        )
    return records


def summarize(decisions: list[dict]) -> dict:
    overall = Counter(row["decision"] for row in decisions)
    by_task: dict[str, Counter] = defaultdict(Counter)
    for row in decisions:
        by_task[row["task"]][row["decision"]] += 1
    return {
        "reviewed_examples": len(decisions),
        "counts": dict(sorted(overall.items())),
        "by_task": {
            task: {"reviewed": sum(counts.values()), **dict(sorted(counts.items()))}
            for task, counts in sorted(by_task.items())
        },
        "ready_to_freeze": overall["change_required"] == 0
        and overall["adjudication_required"] == 0,
        "remaining_adjudication": overall["change_required"]
        + overall["adjudication_required"],
    }


def render_queue(decisions: list[dict]) -> str:
    pending = [row for row in decisions if row["decision"] != "accepted"]
    lines = [
        "# Human-review adjudication queue",
        "",
        "Generated from `review.md`; do not edit this file directly. Correct the gold output",
        "in a separately versioned adjudication pass, then update the original review decision.",
        "",
        f"Pending examples: {len(pending)}",
        "",
        "| # | Task | Decision | Example | Reason |",
        "| ---: | --- | --- | --- | --- |",
    ]
    for row in pending:
        reason = (row["reason"] or "").replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| {row['review_index']} | `{row['task']}` | `{row['decision']}` | "
            f"`{row['example_id']}` | {reason} |"
        )
    lines.append("")
    return "\n".join(lines)


def write_outputs(
    output_dir: Path,
    decisions: list[dict],
    review_records: list[dict],
    summary: dict,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "decisions.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for row in decisions:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "adjudication_queue.md").write_text(
        render_queue(decisions), encoding="utf-8", newline="\n"
    )
    with (output_dir / "review_records.jsonl").open(
        "w", encoding="utf-8", newline="\n"
    ) as handle:
        for row in review_records:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--review", type=Path, default=ROOT / "runs/human-review/review.md"
    )
    parser.add_argument(
        "--suite", type=Path, default=ROOT / "runs/human-review/suite.jsonl"
    )
    parser.add_argument(
        "--predictions",
        type=Path,
        default=ROOT / "runs/eval-repaired-pilot-20261109/predictions.jsonl",
    )
    parser.add_argument("--model", default="repaired_step200")
    parser.add_argument(
        "--output-dir", type=Path, default=ROOT / "runs/human-review"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate and print the summary without writing generated files.",
    )
    args = parser.parse_args()

    entries = parse_review(args.review.read_text(encoding="utf-8"))
    suite_rows = load_jsonl(args.suite)
    decisions = build_decisions(entries, suite_rows)
    review_records = build_review_records(
        suite_rows, decisions, load_jsonl(args.predictions), args.model
    )
    summary = summarize(decisions)
    summary["prepopulated_prediction_records"] = sum(
        row["prediction_available"] for row in review_records
    )
    summary["missing_prediction_records"] = sum(
        not row["prediction_available"] for row in review_records
    )
    summary["evaluated_model"] = args.model
    if not args.check:
        write_outputs(args.output_dir, decisions, review_records, summary)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
