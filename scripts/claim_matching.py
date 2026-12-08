"""Boundary-tolerant claim matching shared by the task and end-to-end scorers.

Exact-text claim F1 gives zero credit when a prediction rewords a claim or
draws its boundary differently from the gold label. The human-reviewed gold
itself paraphrases many claims ("It is housed..." -> "The museum is housed..."),
so exact matching mostly measures wording, not extraction quality.

This module scores content instead:

- A gold claim is *covered* when predictions that substantially overlap it
  jointly contain most of its content words and every number it states.
  Several short predictions may cover one gold claim (over-splitting is
  tolerated). A prediction that swallows three or more complete gold claims
  is flagged as *merged* and earns no recall: the rubric asks for assertions
  that could receive different verdicts to be separated.
- A predicted claim is *valid* when it substantially overlaps a gold claim and
  most of its content words come from those gold claims or, when the source
  text is supplied, from the source itself (so faithful extra detail such as a
  unit conversion is not penalized). Opinions, commands, filler and invented
  content fail.

The result is an approximation that should be read alongside exact-text F1
and the granularity ratio, not a replacement for human review.
"""

from __future__ import annotations

import re

STOPWORDS = frozenset(
    """a an the and or but of to in on at by for from with as is are was were be been
    being it its this that these those there their they them he she his her him i we
    you your our has have had do does did which who whom whose also than then so such
    into onto over about after before while during s""".split()
)
WORD = re.compile(r"[a-z0-9]+(?:[.,][0-9]+)*")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")

COVER = 0.7  # share of a claim's content words that must be accounted for
OVERLAP = 0.6  # minimum containment for a prediction and gold claim to be related
MERGE_LIMIT = 3  # predictions containing this many full gold claims are "merged"


def _normalize_number(token: str) -> str:
    return token.replace(",", "")


def content_tokens(text: str) -> frozenset[str]:
    tokens = set()
    for token in WORD.findall(text.casefold()):
        token = _normalize_number(token) if token[0].isdigit() else token
        if token not in STOPWORDS:
            tokens.add(token)
    return frozenset(tokens)


def numbers(text: str) -> frozenset[str]:
    return frozenset(_normalize_number(value) for value in NUMBER.findall(text))


def _containment(a: frozenset[str], b: frozenset[str]) -> float:
    """Overlap relative to the smaller set: high when either contains the other."""
    smaller = min(len(a), len(b))
    return len(a & b) / smaller if smaller else 0.0


def soft_match(gold: list[str], predicted: list[str], source: str = "") -> dict:
    gold_tokens = [content_tokens(text) for text in gold]
    pred_tokens = [content_tokens(text) for text in predicted]
    gold_numbers = [numbers(text) for text in gold]
    pred_numbers = [numbers(text) for text in predicted]
    source_tokens = content_tokens(source)

    merged = set()
    for p_index, tokens in enumerate(pred_tokens):
        contained = sum(
            1 for g in gold_tokens if g and len(g & tokens) / len(g) >= COVER
        )
        if contained >= MERGE_LIMIT:
            merged.add(p_index)

    covered = []
    for g_index, tokens in enumerate(gold_tokens):
        related = [
            p for p, p_tokens in enumerate(pred_tokens)
            if p not in merged and _containment(tokens, p_tokens) >= OVERLAP
        ]
        union = frozenset().union(*(pred_tokens[p] for p in related)) if related else frozenset()
        union_numbers = frozenset().union(*(pred_numbers[p] for p in related)) if related else frozenset()
        ok = bool(tokens) and len(tokens & union) / len(tokens) >= COVER
        covered.append(ok and gold_numbers[g_index] <= union_numbers)

    valid = []
    for p_index, tokens in enumerate(pred_tokens):
        related = [g for g in gold_tokens if _containment(g, tokens) >= OVERLAP]
        if not related:
            valid.append(False)
            continue
        union = frozenset().union(*related) | source_tokens
        ok = bool(tokens) and len(tokens & union) / len(tokens) >= COVER
        valid.append(ok)

    recall = sum(covered) / len(gold) if gold else (1.0 if not predicted else 0.0)
    precision = sum(valid) / len(predicted) if predicted else (1.0 if not gold else 0.0)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "gold": len(gold),
        "predicted": len(predicted),
        "covered_gold": sum(covered),
        "valid_predictions": sum(valid),
        "merged_predictions": len(merged),
        "recall": recall,
        "precision": precision,
        "f1": f1,
        "covered": covered,
        "valid": valid,
    }


def aggregate(results: list[dict]) -> dict:
    """Micro-average soft-match results across examples."""
    gold = sum(r["gold"] for r in results)
    predicted = sum(r["predicted"] for r in results)
    covered = sum(r["covered_gold"] for r in results)
    valid = sum(r["valid_predictions"] for r in results)
    recall = covered / gold if gold else None
    precision = valid / predicted if predicted else None
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision is not None and recall is not None and precision + recall
        else 0.0
    )
    return {
        "gold_claims": gold,
        "predicted_claims": predicted,
        "content_recall": recall,
        "content_precision": precision,
        "content_f1": f1,
        "granularity": predicted / gold if gold else None,
        "merged_predictions": sum(r["merged_predictions"] for r in results),
    }
