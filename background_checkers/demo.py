"""Offline stand-ins for trying the UI without Tinker or live web search.

``DemoTaskModel`` uses simple rules, not the trained model, so its verdicts
only illustrate the interface. ``CorpusSearchProvider`` searches the
synthetic benchmark documents, whose URLs use the reserved ``.example``
domain. Nothing here makes a network call or costs money.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .search import SearchResult

FIXTURE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "pipeline_eval_v2.json"
STOPWORDS = frozenset(
    "a an and at by for in is of on the to was were it its this that with from as are has have".split()
)
NON_CLAIM = re.compile(
    r"^(?:\d+\.\s*)?(?:please|could you|would you|can you|i think|i hope|i love|i can't|"
    r"honestly|what a|readers should|visitors should|let me|here is)\b",
    re.IGNORECASE,
)
# Case-sensitive so the month "May" is not mistaken for a modal verb.
PREDICTION = re.compile(r"\b(?:will|probably|might|may|should|Will|Probably|Might|Should)\b")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
SENTENCE = re.compile(r"(?<=[.!?])\s+")

DEMO_TEXT = (
    "I love this place. Alder Library opened on May 6, 2014, and its main reading room "
    "has 42 seats. The Brindle tram carried 1,200,000 riders in 2023. Please use the "
    "south door. The Morrow Museum completed its roof renovation in 2020."
)


def _tokens(text: str) -> set[str]:
    """Content words plus whole numbers ("1,200,000" stays one token)."""
    found = re.findall(r"\d+(?:[.,]\d+)*|[a-z]+", text.casefold())
    return {t.replace(",", "") for t in found if t not in STOPWORDS}


def _words(text: str) -> set[str]:
    return {t for t in _tokens(text) if not t[0].isdigit()}


def _numbers(text: str) -> set[str]:
    return {value.replace(",", "") for value in NUMBER.findall(text)}


def judge(claim_text: str, title: str, excerpt: str) -> tuple[str, str]:
    """Demo verdict: the excerpt must mention every word of the claim, then figures decide."""
    words = _words(claim_text)
    coverage = len(words & _words(excerpt + " " + title)) / max(len(words), 1)
    claimed, found = _numbers(claim_text), _numbers(excerpt)
    if coverage < 0.9:
        return "Insufficient Evidence", "The excerpt is related but does not mention every part of the claim."
    if claimed <= found:
        return "Supported", "The excerpt mentions every part of the claim, including its figures."
    if found:
        return "Contradicted", "The excerpt describes the same thing with different figures."
    return "Insufficient Evidence", "The excerpt does not give the figures the claim states."


STANCE = {"Supported": "supports", "Contradicted": "contradicts", "Insufficient Evidence": "context"}


class CorpusSearchProvider:
    name = "demo-corpus"

    def __init__(self, documents: list[dict[str, str]] | None = None) -> None:
        if documents is None:
            documents = json.loads(FIXTURE.read_text(encoding="utf-8"))["documents"]
        self.documents = [
            (SearchResult(d["title"], d["url"], d["snippet"], self.name), _tokens(d["title"] + " " + d["snippet"]))
            for d in documents
        ]

    async def search(self, query: str, limit: int) -> list[SearchResult]:
        terms = _tokens(query)
        ranked = sorted(
            ((len(terms & words), result) for result, words in self.documents),
            key=lambda pair: (-pair[0], pair[1].url),
        )
        return [result for score, result in ranked if score >= 2][:limit]


class DemoTaskModel:
    """Rule-based imitation of the four model tasks, for UI demonstrations."""

    async def __aenter__(self) -> "DemoTaskModel":
        return self

    async def __aexit__(self, *exc) -> None:
        return None

    async def extract_claims(self, text: str) -> dict[str, Any]:
        claims = []
        for sentence in SENTENCE.split(text.strip()):
            sentence = sentence.strip()
            if (
                len(sentence.split()) < 4
                or sentence.endswith(("?", "!"))
                or NON_CLAIM.search(sentence)
                or PREDICTION.search(sentence)
            ):
                continue
            # Split "X, and Y" into two claims, as the trained model is meant to.
            parts = re.split(r",\s+and\s+(?=its |it |the |their )", sentence)
            for part in parts:
                part = part.strip().rstrip(".") + "."
                part = part[0].upper() + part[1:]
                claims.append({"claim_id": f"c{len(claims) + 1}", "claim_text": part, "context": ""})
        return {"claims": claims}

    async def plan_search(self, claim: dict[str, Any]) -> dict[str, Any]:
        query = f"{claim['claim_text']} {claim.get('context', '')}".strip()
        return {"claim_id": claim["claim_id"], "tool": "web_search", "arguments": {"query": query}}

    async def select_evidence(self, claim: dict[str, Any], search_results: list[dict[str, Any]]) -> dict[str, Any]:
        # Rank by shared words first so a matching number in an unrelated
        # document (the bus report for a tram claim) cannot win.
        words, values = _words(claim["claim_text"]), _numbers(claim["claim_text"])
        scored = sorted(
            (
                (len(words & _words(r["excerpt"] + " " + r["title"])),
                 len(values & _numbers(r["excerpt"])), r)
                for r in search_results
            ),
            key=lambda item: (-item[0], -item[1]),
        )
        evidence = [
            {
                "source_id": r["source_id"], "title": r["title"], "url": r["url"],
                "excerpt": r["excerpt"], "quality": "medium",
                "stance": STANCE[judge(claim["claim_text"], r["title"], r["excerpt"])[0]],
            }
            for score, _, r in scored[:2] if score >= 3
        ]
        return {
            "claim_id": claim["claim_id"],
            "evidence": evidence,
            "needs_refinement": not evidence,
            "refinement_reason": None if evidence else "No closely matching document.",
        }

    async def evaluate_claim(self, claim: dict[str, Any], evidence: list[dict[str, Any]]) -> dict[str, Any]:
        if not evidence:
            return {"claim_id": claim["claim_id"], "label": "Insufficient Evidence",
                    "explanation": "Demo rules found no matching document.", "source_ids": []}
        best = evidence[0]
        label, why = judge(claim["claim_text"], best["title"], best["excerpt"])
        return {
            "claim_id": claim["claim_id"], "label": label,
            "explanation": f"Demo rule, not the trained model: {why}",
            "source_ids": [best["source_id"]],
        }
