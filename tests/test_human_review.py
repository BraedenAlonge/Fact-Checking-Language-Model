from __future__ import annotations

import unittest

from scripts.summarize_human_review import (
    build_decisions,
    build_review_records,
    normalize_mark,
    parse_review,
    summarize,
)


class HumanReviewTests(unittest.TestCase):
    def test_parse_review_and_normalize_marks(self) -> None:
        entries = parse_review(
            """# claim extraction

## 1. accepted-id

Mark: yes

Reason:

## 2. rejected-id

Mark: No

Reason: The label omits a claim.

# search planning

## 3. unsure-id

Mark: Unsure, mostly yes

Reason: Needs a second reviewer.
"""
        )
        self.assertEqual(
            [entry.example_id for entry in entries],
            ["accepted-id", "rejected-id", "unsure-id"],
        )
        self.assertEqual(normalize_mark(entries[0].mark), "accepted")
        self.assertEqual(normalize_mark(entries[1].mark), "change_required")
        self.assertEqual(normalize_mark(entries[2].mark), "adjudication_required")

    def test_nonaccepted_entry_requires_reason(self) -> None:
        with self.assertRaisesRegex(ValueError, "needs a reason"):
            parse_review(
                """# claim extraction
## 1. example
Mark: no
Reason:
"""
            )

    def test_build_decisions_validates_task_and_summarizes(self) -> None:
        entries = parse_review(
            """# claim extraction
## 1. a
Mark: yes
Reason:
# search planning
## 2. b
Mark: unsure
Reason: Check the date.
"""
        )
        suite = [
            {"example_id": "a", "task": "claim_extraction", "gold": "{}"},
            {"example_id": "b", "task": "search_planning", "gold": "{}"},
        ]
        decisions = build_decisions(entries, suite)
        result = summarize(decisions)
        self.assertEqual(result["reviewed_examples"], 2)
        self.assertEqual(result["remaining_adjudication"], 1)
        self.assertFalse(result["ready_to_freeze"])

    def test_build_review_records_joins_selected_model(self) -> None:
        entries = parse_review(
            """# claim extraction
## 1. a
Mark: yes
Reason:
"""
        )
        suite = [
            {
                "example_id": "a",
                "task": "claim_extraction",
                "source_dataset": "sample",
                "stratum": "sample|claims",
                "user": "A fact.",
                "gold": '{"claims": []}',
            }
        ]
        decisions = build_decisions(entries, suite)
        predictions = [
            {
                "model": "candidate",
                "example_id": "a",
                "task": "claim_extraction",
                "expected": '{"claims": []}',
                "prediction": '{"claims": []}',
                "error": None,
                "scores": {"strict_schema": True},
            }
        ]
        records = build_review_records(suite, decisions, predictions, "candidate")
        self.assertEqual(records[0]["evaluated_model"], "candidate")
        self.assertTrue(records[0]["automated_scores"]["strict_schema"])
        self.assertEqual(records[0]["human_review"]["decision"], "accepted")

    def test_build_review_records_marks_missing_prediction(self) -> None:
        entries = parse_review(
            """# claim extraction
## 1. a
Mark: yes
Reason:
"""
        )
        suite = [{"example_id": "a", "task": "claim_extraction", "gold": "{}"}]
        decisions = build_decisions(entries, suite)
        records = build_review_records(suite, decisions, [], "candidate")
        self.assertFalse(records[0]["prediction_available"])
        self.assertIsNone(records[0]["prediction"])


if __name__ == "__main__":
    unittest.main()
