"""Rescore saved predictions on the fixed 96-item suite, optionally with corrected gold.

No model calls. Reuses the scoring code in evaluate_tinker_checkpoint.py; the
tinker imports there are stubbed because only build_suite/score_row/summarize
are used.

  python scripts/rescore_corrected.py [--corrections runs/human-review/corrections.jsonl]
"""

from __future__ import annotations

import argparse
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

for name in ["tinker", "tinker_cookbook", "tinker_cookbook.renderers", "tinker_cookbook.tokenizer_utils"]:
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["tinker_cookbook"].renderers = sys.modules["tinker_cookbook.renderers"]
sys.modules["tinker_cookbook.tokenizer_utils"].get_tokenizer = None
sys.path.insert(0, str(ROOT / "scripts"))
import evaluate_tinker_checkpoint as ev  # noqa: E402

PREDICTIONS = {
    "base": ROOT / "runs/eval-repaired-suite-baseline-20261109/predictions.jsonl",
    "repaired_step200": ROOT / "runs/eval-repaired-pilot-20261109/predictions.jsonl",
}


def load_suite(corrections: Path | None) -> list[dict]:
    suite = ev.build_suite(ev.load_rows(ROOT / "data/tinker/pilot_eval.jsonl"), 24, 5870)
    if corrections:
        fixes = {}
        for line in corrections.read_text(encoding="utf-8").splitlines():
            if line.strip():
                item = json.loads(line)
                fixes[item["example_id"]] = item["expected"]
        ids = {row["example_id"] for row in suite}
        missing = sorted(set(fixes) - ids)
        if missing:
            print(f"# {len(missing)} corrections are not in the scored suite and are skipped: {missing}", file=sys.stderr)
        for row in suite:
            if row["example_id"] in fixes:
                expected = fixes[row["example_id"]]
                if not isinstance(expected, str):
                    expected = json.dumps(expected, ensure_ascii=False)
                row["messages"] = row["messages"][:2] + [{"role": "assistant", "content": expected}]
    return suite


def reviewed_ids() -> set[str]:
    path = ROOT / "runs/human-review/suite.jsonl"
    return {json.loads(line)["example_id"] for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def rescore(suite: list[dict]) -> dict:
    by_id = {row["example_id"]: row for row in suite}
    predictions = []
    for label, path in PREDICTIONS.items():
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        rows = [r for r in rows if r["model"] == label]
        rows = [r for r in rows if r["example_id"] in by_id]
        assert {r["example_id"] for r in rows} == set(by_id), f"{label}: suite mismatch"
        for item in rows:
            item["scores"] = ev.score_row(by_id[item["example_id"]], item.get("prediction", ""))
            predictions.append(item)
    return ev.summarize(predictions, suite)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corrections", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--reviewed-only", action="store_true",
                        help="score only suite items that appear in runs/human-review/suite.jsonl")
    args = parser.parse_args()
    suite = load_suite(args.corrections)
    if args.reviewed_only:
        keep = reviewed_ids()
        suite = [row for row in suite if row["example_id"] in keep]
    summary = rescore(suite)
    text = json.dumps(summary, indent=2)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
