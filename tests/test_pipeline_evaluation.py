import unittest

from scripts.evaluate_pipeline import score_case, summarize


def result(text, verdict, urls=()):
    return {
        "claim": {"claim_text": text},
        "evaluation": {"label": verdict},
        "citations": [{"url": url} for url in urls],
        "search_attempts": [],
    }


class PipelineEvaluationTests(unittest.TestCase):
    def test_full_pipeline_denominator_includes_unextracted_claims(self):
        url = "https://benchmark.example/library"
        case = {"id": "library", "claims": [
            {"text": "It has 42 seats.", "aliases": ["Alder Library has 42 seats."],
             "label": "Supported", "source_urls": [url]},
            {"text": "It opened in 2014.", "label": "Supported", "source_urls": [url]},
        ]}
        report = {
            "claims": [
                result("Alder Library has 42 seats", "Supported", [url + "?utm_source=test"]),
                result("It has 42 seats.", "Supported", [url]),
                result("It has 24 seats.", "Supported", [url]),
            ],
            "claim_extraction": {"total_generated": 3},
        }
        score = score_case(case, report)
        self.assertEqual(score["missed"], ["It opened in 2014."])
        self.assertEqual(
            [row["outcome"] for row in score["outputs"]],
            ["correct_cited", "duplicate_output", "unmatched_output"],
        )
        metrics = summarize([{"score": score, "extraction_error": None}])
        self.assertEqual(metrics["correct_cited_verdict_rate"], 0.5)
        self.assertEqual(metrics["claim_precision"], 1 / 3)

    def test_correct_label_with_wrong_citation_does_not_pass(self):
        case = {"id": "survey", "claims": [
            {"text": "It has 42 seats.", "label": "Insufficient Evidence",
             "source_urls": ["https://benchmark.example/scope"]},
        ]}
        report = {
            "claims": [result("It has 42 seats.", "Insufficient Evidence")],
            "claim_extraction": {"total_generated": 1},
        }
        self.assertEqual(
            score_case(case, report)["counts"]["missing_accepted_citation"], 1
        )

    def test_extraction_failure_is_not_a_correct_empty_result(self):
        score = score_case({"id": "request", "claims": []}, None)
        self.assertEqual(score["counts"]["correct_empty_cases"], 0)


class PipelineBenchmarkV2Tests(unittest.TestCase):
    URL = "https://benchmark.example/calder-harbour"

    def case(self):
        return {"id": "harbour", "claims": [
            {"text": "Its harbour was dredged in 2016 to a depth of 15 metres.",
             "label": "Contradicted", "source_urls": [self.URL]},
            {"text": "It handled 3.4 million tonnes of cargo in 2022.",
             "label": "Supported", "source_urls": [self.URL]},
        ], "non_claims": ["Visitors should book ferry tickets early."]}

    def test_reworded_claim_with_same_numbers_gets_fuzzy_credit(self):
        report = {"claims": [
            result("Port Calder's harbour was dredged in 2016 to a depth of 15 metres",
                   "Contradicted", [self.URL]),
        ], "claim_extraction": {"total_generated": 1}}
        score = score_case(self.case(), report)
        self.assertEqual(score["outputs"][0]["match"], "fuzzy")
        self.assertEqual(score["counts"]["correct_cited"], 1)

    def test_changed_number_never_fuzzy_matches(self):
        report = {"claims": [
            result("Its harbour was dredged in 2016 to a depth of 12 metres.", "Supported", [self.URL]),
        ], "claim_extraction": {"total_generated": 1}}
        self.assertEqual(score_case(self.case(), report)["outputs"][0]["outcome"], "unmatched_output")

    def test_extracted_non_claims_lower_end_to_end_precision(self):
        clean = {"claims": [
            result("Its harbour was dredged in 2016 to a depth of 15 metres.", "Contradicted", [self.URL]),
            result("It handled 3.4 million tonnes of cargo in 2022.", "Supported", [self.URL]),
        ], "claim_extraction": {"total_generated": 2}}
        noisy = {"claims": clean["claims"] + [
            result("Visitors should book ferry tickets early.", "Insufficient Evidence"),
        ], "claim_extraction": {"total_generated": 3}}
        clean_summary = summarize([{"score": score_case(self.case(), clean), "extraction_error": None}])
        noisy_summary = summarize([{"score": score_case(self.case(), noisy), "extraction_error": None}])
        self.assertEqual(clean_summary["end_to_end_f1"], 1.0)
        self.assertEqual(noisy_summary["non_claim_outputs"], 1)
        self.assertEqual(noisy_summary["end_to_end_recall"], 1.0)
        self.assertAlmostEqual(noisy_summary["end_to_end_precision"], 2 / 3)
        self.assertLess(noisy_summary["end_to_end_f1"], clean_summary["end_to_end_f1"])

    def test_label_breakdown_counts_resolved_claims(self):
        report = {"claims": [
            result("Its harbour was dredged in 2016 to a depth of 15 metres.", "Supported", [self.URL]),
            result("It handled 3.4 million tonnes of cargo in 2022.", "Supported", [self.URL]),
        ], "claim_extraction": {"total_generated": 2}}
        metrics = summarize([{"score": score_case(self.case(), report), "extraction_error": None}])
        self.assertEqual(metrics["resolved_by_gold_label"], {"contradicted": 0.0, "supported": 1.0})

    def test_v2_fixture_is_valid_and_every_cited_source_is_retrievable(self):
        import asyncio
        import json
        from pathlib import Path

        from scripts.evaluate_pipeline import CorpusSearch, claim_lookup

        path = Path(__file__).parent / "fixtures" / "pipeline_eval_v2.json"
        suite = json.loads(path.read_text(encoding="utf-8"))
        urls = {doc["url"] for doc in suite["documents"]}
        search = CorpusSearch(suite["documents"])
        for case in suite["cases"]:
            claim_lookup(case)
            for claim in case["claims"]:
                self.assertIn(claim["label"], {"Supported", "Contradicted", "Insufficient Evidence"})
                self.assertTrue(set(claim["source_urls"]) <= urls, claim["text"])
                if claim["source_urls"]:
                    found = {r.url for r in asyncio.run(search.search(claim["text"], 4))}
                    self.assertTrue(found & set(claim["source_urls"]), claim["text"])
