import json
import unittest

from scripts.evaluate_tinker_checkpoint import score_row


class CheckpointEvaluationTests(unittest.TestCase):
    def test_malformed_empty_claim_reply_is_not_a_correct_negative(self):
        row = {
            "task": "claim_extraction",
            "messages": [{"content": ""}, {"content": "Please sit."},
                         {"content": json.dumps({"claims": []})}],
        }
        invalid = (
            '{"claims":null}', '{"claims":[{"text":"Please sit."}]}',
            '{"claims":[{"claim_text":42}]}',
        )
        for prediction in invalid:
            with self.subTest(prediction=prediction):
                scores = score_row(row, prediction)
                self.assertTrue(scores["valid_json"])
                self.assertFalse(scores["strict_schema"])
                self.assertFalse(scores["no_claim_correct"])
        self.assertTrue(score_row(row, '{"claims":[]}')["no_claim_correct"])
