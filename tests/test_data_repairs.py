from __future__ import annotations

import unittest

from scripts.build_factcheck_data import claim_preserving_query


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


if __name__ == "__main__":
    unittest.main()
