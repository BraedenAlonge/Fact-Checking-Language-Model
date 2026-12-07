from __future__ import annotations

import unittest
from pathlib import Path

from scripts.freeze_human_review_suite import corrected_gold, freeze
from scripts.summarize_human_review import build_decisions, load_jsonl, parse_review


class FreezeHumanReviewTests(unittest.TestCase):
    def test_repository_review_has_complete_correction_coverage(self) -> None:
        root = Path(__file__).resolve().parents[1]
        suite = load_jsonl(root / "runs/human-review/suite.jsonl")
        entries = parse_review((root / "runs/human-review/review.md").read_text(encoding="utf-8"))
        decisions = build_decisions(entries, suite)
        frozen = freeze(suite, decisions)
        self.assertEqual(len(frozen), 96)
        self.assertEqual(sum(row["review"]["corrected"] for row in frozen), 38)

    def test_search_correction_preserves_full_claim(self) -> None:
        row = {
            "example_id": "example-search_planning",
            "task": "search_planning",
            "user": '{"claim_id":"c1","claim_text":"In 2026,  A won 7 races."}',
            "gold": "{}",
        }
        result = corrected_gold(row, {"reason": "Material details were omitted."})
        self.assertEqual(result["arguments"]["query"], "In 2026, A won 7 races.")

    def test_claim_evaluation_correction_is_conservative(self) -> None:
        row = {
            "example_id": "example-claim_evaluation",
            "task": "claim_evaluation",
            "gold": '{"claim_id":"c1","label":"Supported","explanation":"old","source_ids":["s1"]}',
        }
        result = corrected_gold(row, {"reason": "The excerpt does not settle the claim."})
        self.assertEqual(result["label"], "Insufficient Evidence")
        self.assertEqual(result["source_ids"], ["s1"])


if __name__ == "__main__":
    unittest.main()
