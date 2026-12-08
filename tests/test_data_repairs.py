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


class ExtractionCurationTests(unittest.TestCase):
    def test_claimbuster_passages_mix_and_preserve_claims_in_order(self) -> None:
        from scripts.build_factcheck_data import claimbuster_passages

        rows = [{"text": f"The deficit was {i} billion dollars.", "label": 1} for i in range(20)]
        rows += [{"text": f"I think answer {i} was unclear.", "label": 2} for i in range(60)]
        passages = claimbuster_passages(rows, seed="test")
        used = [claim for _, claims in passages for claim in claims]
        self.assertEqual(len(used), len(set(used)))
        self.assertEqual(len(used), 20)
        for passage, claims in passages:
            self.assertGreaterEqual(passage.count("."), 3)
            positions = [passage.index(claim) for claim in claims]
            self.assertEqual(positions, sorted(positions))
            self.assertNotIn("I think", " ".join(claims))

    def test_claimbuster_passages_ignore_unimportant_factual_label(self) -> None:
        from scripts.build_factcheck_data import claimbuster_passages

        rows = [{"text": "You know, I saw a movie.", "label": 0}]
        rows += [{"text": f"Remark number {i} here.", "label": 2} for i in range(10)]
        self.assertEqual(claimbuster_passages(rows, seed="x"), [])

    def test_wice_cleaning_and_name_filter(self) -> None:
        from scripts.build_factcheck_data import clean_wice_text, introduces_new_names

        self.assertEqual(clean_wice_text("range is 50\ufffdm  (55\ufffdyd)"), "range is 50 m (55 yd)")
        sentence = "He founded the label in 1983."
        self.assertFalse(introduces_new_names(sentence, ["He founded the label.", "The label was founded in 1983."]))
        self.assertTrue(introduces_new_names(sentence, ["Jon Van Caneghem founded the label."]))

    def test_claimbuster_passages_drop_first_person_promises(self) -> None:
        from scripts.build_factcheck_data import claimbuster_passages

        rows = [{"text": "I will veto any cut to Social Security.", "label": 1},
                {"text": "Unemployment fell to 5 percent last year.", "label": 1}]
        rows += [{"text": f"Remark number {i} here.", "label": 2} for i in range(20)]
        claims = [c for _, cs in claimbuster_passages(rows, seed="p") for c in cs]
        self.assertEqual(claims, ["Unemployment fell to 5 percent last year."])
