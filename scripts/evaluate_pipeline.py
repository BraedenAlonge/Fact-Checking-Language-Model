"""Compare pipeline configurations against a fixed, searchable evidence corpus."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from background_checkers.model import DEFAULT_CHECKPOINT, ModelResponseError, TinkerTaskModel
from background_checkers.pipeline import PipelineConfig, PrototypePipeline
from background_checkers.retrieval import PageRetriever
from background_checkers.search import SearchResult, canonicalize_url
from scripts.build_factcheck_data import PROMPTS
from scripts.claim_matching import content_tokens, numbers


CANDIDATE = (
    "tinker://38046c2f-c6c1-53f9-88b9-b0d3692c46ae:train:0/"
    "sampler_weights/000200"
)
SPAN_PROMPT = PROMPTS["claim_extraction"] + (
    ' Use exactly {"claims":[{"claim_id":"c1","claim_text":"...",'
    '"context":"..."}]}. Use an empty context when the claim is self-contained. '
    'Read every sentence, including the last. If there are no claims, return {"claims":[]}.'
)


def normalize_claim(text: str) -> str:
    # Preserve numbers, internal punctuation and negation.
    return " ".join(text.casefold().split()).rstrip(".")


FUZZY_MATCH = 0.75  # content-token F1 needed to credit a reworded claim


def claim_lookup(case: dict) -> dict[str, int]:
    lookup = {}
    for index, claim in enumerate(case["claims"]):
        for text in [claim["text"], *claim.get("aliases", [])]:
            key = normalize_claim(text)
            if not key or (key in lookup and lookup[key] != index):
                raise ValueError(f"Invalid or ambiguous claim alias in {case['id']}: {text!r}")
            lookup[key] = index
    for text in case.get("non_claims", []):
        if normalize_claim(text) in lookup:
            raise ValueError(f"Non-claim also listed as a claim in {case['id']}: {text!r}")
    return lookup


def _token_f1(a: frozenset[str], b: frozenset[str]) -> float:
    shared = len(a & b)
    return 2 * shared / (len(a) + len(b)) if shared else 0.0


def match_output(text: str, case: dict, lookup: dict[str, int]) -> tuple[str, int | None]:
    """Classify one extracted claim as exact, fuzzy, non-claim or unmatched.

    Fuzzy matches must share most content words with the gold claim or one of
    its aliases and state exactly the same numbers, so "820,000 riders" never
    matches "1,200,000 riders". A tie between two gold claims is unmatched.
    """

    key = normalize_claim(text)
    if key in lookup:
        return "exact", lookup[key]
    tokens, values = content_tokens(text), numbers(text)
    for non_claim in case.get("non_claims", []):
        if key == normalize_claim(non_claim) or _token_f1(tokens, content_tokens(non_claim)) >= FUZZY_MATCH:
            return "non_claim", None
    best, best_index, tied = 0.0, None, False
    for index, claim in enumerate(case["claims"]):
        score = max(
            (_token_f1(tokens, content_tokens(option))
             for option in [claim["text"], *claim.get("aliases", [])]
             if numbers(option) == values),
            default=0.0,
        )
        if score > best:
            best, best_index, tied = score, index, False
        elif score == best and score:
            tied = True
    if best >= FUZZY_MATCH and not tied:
        return "fuzzy", best_index
    return "unmatched", None


class CorpusSearch:
    name = "fixed-corpus"

    def __init__(self, documents: list[dict]) -> None:
        self.documents = [
            (SearchResult(row["title"], row["url"], row["snippet"], self.name),
             self.tokens(row["title"] + " " + row["snippet"]))
            for row in documents
        ]

    @staticmethod
    def tokens(text: str) -> set[str]:
        return set(re.findall(r"\w+", text.casefold())) - {
            "a", "an", "and", "at", "by", "for", "in", "is", "of", "on", "the", "to", "was",
        }

    async def search(self, query: str, limit: int) -> list[SearchResult]:
        terms = self.tokens(query)
        ranked = [(len(terms & words), result) for result, words in self.documents]
        ranked.sort(key=lambda pair: (-pair[0], pair[1].url))
        return [result for score, result in ranked if score][:limit]


def label_key(label: str) -> str:
    return label.casefold().replace(" ", "_")


def score_case(case: dict, report: dict | None) -> dict:
    lookup = claim_lookup(case)
    gold = case["claims"]
    rows = report["claims"] if report else []
    seen = set()
    outcomes = []
    counts = Counter(gold_claims=len(gold), emitted_claims=len(rows))
    for claim in gold:
        counts[f"gold_{label_key(claim['label'])}"] += 1
    for row in rows:
        text = row["claim"]["claim_text"]
        match_type, index = match_output(text, case, lookup)
        if match_type == "non_claim":
            outcome = "non_claim_output"
        elif index is None:
            outcome = "unmatched_output"
        elif index in seen:
            outcome = "duplicate_output"
        else:
            seen.add(index)
            counts[f"{match_type}_matches"] += 1
            target = gold[index]
            verdict = (row.get("evaluation") or {}).get("label")
            cited = {canonicalize_url(item["url"]) for item in row["citations"]} - {""}
            accepted = {canonicalize_url(url) for url in target.get("source_urls", [])}
            if verdict != target["label"]:
                outcome = "wrong_verdict" if verdict else "claim_processing_error"
            elif cited & accepted:
                outcome = "correct_cited"
            elif verdict == "Insufficient Evidence" and not accepted and not cited:
                had_search_error = any(
                    attempt.get("search_error") for attempt in row["search_attempts"]
                )
                outcome = "claim_processing_error" if had_search_error else "correct_abstention"
            else:
                outcome = "missing_accepted_citation"
            if outcome in ("correct_cited", "correct_abstention"):
                counts[f"resolved_{label_key(target['label'])}"] += 1
        counts[outcome] += 1
        outcomes.append({"text": text, "gold_index": index, "match": match_type, "outcome": outcome})
    counts["matched_claims"] = len(seen)
    counts["missed_claims"] = len(gold) - len(seen)
    counts["truncated_outputs"] = (
        report["claim_extraction"]["total_generated"] - len(rows) if report else 0
    )
    counts["negative_cases"] = int(not gold)
    counts["correct_empty_cases"] = int(not gold and report is not None and not rows)
    return {
        "counts": dict(counts),
        "missed": [item["text"] for index, item in enumerate(gold) if index not in seen],
        "outputs": outcomes,
    }


def _f1(precision: float | None, recall: float | None) -> float | None:
    if precision is None or recall is None:
        return None
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def summarize(records: list[dict]) -> dict:
    """Aggregate case scores.

    The headline is ``end_to_end_f1``. Its recall is the share of gold claims
    that were extracted, labelled correctly and cited (or correctly abstained
    with no source in the corpus). Its precision divides the same count by
    every claim the pipeline emitted, so extracted opinions, commands,
    hallucinated claims and duplicates all lower the score.
    """

    total: Counter = Counter()
    for record in records:
        total.update(record["score"]["counts"])

    def ratio(numerator: int, denominator: int) -> float | None:
        return numerator / denominator if denominator else None

    resolved = total["correct_cited"] + total["correct_abstention"]
    claim_precision = ratio(total["matched_claims"], total["emitted_claims"])
    claim_recall = ratio(total["matched_claims"], total["gold_claims"])
    e2e_precision = ratio(resolved, total["emitted_claims"])
    e2e_recall = ratio(resolved, total["gold_claims"])
    labels = sorted({key[5:] for key in total if key.startswith("gold_") and key != "gold_claims"})
    return {
        "passages": len(records),
        "extraction_errors": sum(bool(row["extraction_error"]) for row in records),
        "counts": dict(total),
        "end_to_end_f1": _f1(e2e_precision, e2e_recall),
        "end_to_end_precision": e2e_precision,
        "end_to_end_recall": e2e_recall,
        "claim_recall": claim_recall,
        "claim_precision": claim_precision,
        "claim_f1": _f1(claim_precision, claim_recall),
        "non_claim_outputs": total["non_claim_output"],
        "unmatched_outputs": total["unmatched_output"],
        "correct_cited_verdict_rate": ratio(total["correct_cited"], total["gold_claims"]),
        "correct_resolution_rate": e2e_recall,
        "resolved_by_gold_label": {
            label: ratio(total[f"resolved_{label}"], total[f"gold_{label}"]) for label in labels
        },
        "no_claim_accuracy": ratio(total["correct_empty_cases"], total["negative_cases"]),
    }


async def compare(args, suite: dict, plan: dict) -> None:
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "plan.json").write_text(
        json.dumps(plan, indent=2) + "\n", encoding="utf-8"
    )
    search = CorpusSearch(suite["documents"])
    config = PipelineConfig(checkpoint=args.checkpoint, fetch_pages=False, search_results_per_attempt=4)
    summary = {}
    for name, options in plan["variants"].items():
        records = []
        print(f"Running {name} on {len(suite['cases'])} passages", flush=True)
        async with TinkerTaskModel(checkpoint=args.checkpoint, **options) as model:
            pipeline = PrototypePipeline(model, search, PageRetriever(), config)
            with (args.output / f"{name}.jsonl").open("x", encoding="utf-8") as handle:
                for case in suite["cases"]:
                    report, error = None, None
                    try:
                        report = await pipeline.run(case["text"])
                    except ModelResponseError as exc:
                        error = str(exc)
                    record = {
                        "id": case["id"], "extraction_error": error, "report": report,
                        "score": score_case(case, report),
                    }
                    records.append(record)
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                    handle.flush()
        summary[name] = summarize(records)
        (args.output / "summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )
    print(json.dumps(summary, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, default=ROOT / "tests/fixtures/pipeline_eval_v2.json")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--checkpoint", default=DEFAULT_CHECKPOINT)
    parser.add_argument("--extraction-checkpoint", default=CANDIDATE)
    parser.add_argument("--execute", action="store_true", help="Allow paid Tinker inference.")
    args = parser.parse_args()
    suite_bytes = args.suite.read_bytes()
    suite = json.loads(suite_bytes)
    for case in suite["cases"]:
        claim_lookup(case)
    variants = {
        "baseline": {},
        "span_prompt": {"extraction_prompt": SPAN_PROMPT},
        "extraction_adapter": {
            "extraction_checkpoint": args.extraction_checkpoint,
            "extraction_prompt": SPAN_PROMPT,
        },
    }
    plan = {
        "execute": args.execute, "suite": str(args.suite), "passages": len(suite["cases"]),
        "suite_sha256": hashlib.sha256(suite_bytes).hexdigest(),
        "gold_claims": sum(len(case["claims"]) for case in suite["cases"]),
        "downstream_checkpoint": args.checkpoint, "variants": variants,
    }
    print(json.dumps(plan, indent=2), flush=True)
    if args.execute:
        asyncio.run(compare(args, suite, plan))


if __name__ == "__main__":
    main()
