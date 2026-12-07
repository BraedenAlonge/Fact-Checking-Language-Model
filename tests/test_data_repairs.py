from __future__ import annotations

import unittest

from scripts.build_factcheck_data import (
    PROMPTS,
    claim_preserving_query,
    source_preserving_claims,
    stable_hash_eval,
)


class DataRepairTests(unittest.TestCase):
    def test_claim_preserving_query_keeps_material_details(self) -> None:
        claim = "In 2026,  Jannik Sinner\nwon  three titles in Rome."
        self.assertEqual(
            claim_preserving_query(claim),
            "In 2026, Jannik Sinner won three titles in Rome.",
        )

    def test_claim_preserving_query_does_not_drop_numbers(self) -> None:
        query = claim_preserving_query("The population was 7,028 on April 1, 2020.")
        self.assertIn("7,028", query)
        self.assertIn("2020", query)

    def test_source_preserving_claims_keep_sentence_boundaries(self) -> None:
        text = (
            "Kim Casali was an Italian artist and created Love is... in 1970. "
            "The strip was published in more than ninety countries."
        )
        claims = source_preserving_claims(text, "Biography of Kim Casali.")
        self.assertEqual([claim["claim_text"] for claim in claims], [
            "Kim Casali was an Italian artist and created Love is... in 1970.",
            "The strip was published in more than ninety countries.",
        ])
        self.assertTrue(all(claim["claim_text"] in text for claim in claims))

    def test_extraction_prompt_requires_exhaustive_source_spans(self) -> None:
        prompt = PROMPTS["claim_extraction"]
        self.assertIn("entire input", prompt)
        self.assertIn("exact contiguous span", prompt)
        self.assertIn("keep tightly coupled details together", prompt)
        self.assertIn("list markers", prompt)

    def test_stable_hash_eval_keeps_duplicates_together(self) -> None:
        text = "The same response must always use the same local split."
        self.assertEqual(stable_hash_eval(text), stable_hash_eval(text))


if __name__ == "__main__":
    unittest.main()
