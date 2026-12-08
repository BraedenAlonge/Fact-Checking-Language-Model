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
