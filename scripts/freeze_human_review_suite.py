"""Apply completed human-review notes and freeze evaluation suite version 1."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from background_checkers.schemas import (
    validate_claim_evaluation,
    validate_claim_extraction,
    validate_evidence_selection,
    validate_search_planning,
)
from scripts.build_factcheck_data import PROMPTS
from scripts.summarize_human_review import build_decisions, load_jsonl, parse_review


def claims(context: str, *texts: str) -> dict:
    return {
        "claims": [
            {"claim_id": f"c{index}", "claim_text": text, "context": context}
            for index, text in enumerate(texts, 1)
        ]
    }


CLAIM_EXTRACTION_CORRECTIONS = {
    "wice-test-test03508-claim_extraction": claims(
        "Neil Bush. Personal life.",
        "Bush was married to Sharon Bush for 23 years.",
        "Sharon Bush was born on May 19, 1952.",
        "Bush and Sharon have three children: Lauren Pierce Bush, Pierce Mallon Bush, and Ashley Walker Bush.",
        "Lauren Pierce Bush was born on June 25, 1984.",
        "Pierce Mallon Bush was born on March 11, 1986.",
        "Ashley Walker Bush was born on February 7, 1989.",
        "Bush and Sharon divorced in April 2003.",
        "Bush's divorce deposition gained public attention.",
        "In his divorce deposition, Bush admitted to several sexual encounters in Thailand and Hong Kong.",
        "Sharon gained custody of their minor child Ashley.",
        "Ashley was estranged from her father for a while.",
    ),
    "wice-dev-dev01662-claim_extraction": claims(
        "Wewoka, Oklahoma. Culture: Museums.",
        "The Seminole National Museum opened in 1974 after about ten years of planning by the Seminole community in Oklahoma.",
        "The museum is housed in a native stone building that initially served as the Wewoka Community Center.",
        "The building was built by the Works Progress Administration in 1934.",
        "The museum operates as a non-profit organization.",
        "The museum does not charge visitors an admission fee.",
        "The building expanded from 1,800 square feet to 4,000 square feet.",
        "The museum includes display space, a research library, an arts and crafts center, an art gallery, a small office, and a gift shop.",
        "The museum offers educational courses on site and on the road in Oklahoma and elsewhere in the United States.",
        "The museum estimates that it has had over half a million visitors since opening.",
        "The museum estimates that it has had visitors from every U.S. state and over 100 other countries.",
    ),
    "factcheck_bench-eval-179-claim_extraction": {"claims": []},
    "wice-dev-dev02478-claim_extraction": claims(
        "Ray Park. Career.",
        "ComiCon 2007 saw the premiere of the teaser trailer for Descendants.",
        "Descendants is a comic book adaptation based on an independent comic by writer Joey Andrade.",
        "Park appeared as Edgar in the fourth season of Heroes.",
        "Park was included in the motion-capture team for the 2008 James Bond video-game adaptation of Quantum of Solace.",
        "In Hellbinders, Park plays a soulless mercenary.",
        "In Hellbinders, Park's character joins an elite assassin and Esteban Cueto to defeat Legion.",
        "Esteban Cueto is the last remaining member of the long-dead Knights Templar.",
        "Park narrated the introduction of The FireBreather on February 26, 2010 at Detroit Autorama 2010.",
        "The FireBreather is a car from Classic Design Concepts.",
        "The FireBreather appears in Park's supernatural thriller Jinn.",
        "In 2011, Park guest-starred in Nikita as the London Guardian, Brendan.",
        "Park reprised his role as Darth Maul in Solo: A Star Wars Story in 2018.",
        "Sam Witwer provided Darth Maul's voice in Solo: A Star Wars Story.",
        "In 2019, during Star Wars Celebration, Dave Filoni revealed that Park reprised his role as Maul for the final season of Star Wars: The Clone Wars.",
        "Park reprised his role as Maul through motion-capture performance.",
    ),
    "factcheck_bench-eval-2642-claim_extraction": claims(
        "How does the author make the renewable-energy statement persuasive?",
        "Scientific evidence shows that fossil fuels negatively affect the environment and human health.",
    ),
    "wice-test-test04456-claim_extraction": claims(
        "Ra Mi-ran. Career.",
        "Before making her film debut in Lady Vengeance in 2005, Ra Mi-ran spent years acting in theatre.",
        "Ra Mi-ran appeared in more than 40 films before receiving acclaim or public recognition.",
        "Ra Mi-ran received acclaim after starring in Dancing Queen in 2012.",
        "A review called Ra Mi-ran the standout as the protagonist's best friend and hairdresser in Dancing Queen.",
        "Ra Mi-ran portrayed a young boy's mother in Hope in 2013.",
        "Ra Mi-ran won Best Supporting Actress at the 34th Blue Dragon Film Awards for Hope.",
        "Ra Mi-ran appeared in The Himalayas in 2015.",
        "Ra Mi-ran won Best Supporting Actress at the 52nd Baeksang Arts Awards for The Himalayas.",
        "Ra Mi-ran was noted as a scene stealer in Reply 1988 in 2015.",
        "Ra Mi-ran played a North Korean defector in Dance Town in 2011.",
        "Variety called Ra Mi-ran's Dance Town performance riveting and a landmark performance.",
        "Ra Mi-ran played one of the three leads in Avengers Social Club.",
        "Avengers Social Club drew high ratings.",
    ),
    "factcheck_bench-eval-240-claim_extraction": claims(
        "On average, how many stars are formed each year in the Milky Way?",
        "The Milky Way produces about one new star per year on average.",
        "The Milky Way is a vast galaxy with billions of stars.",
    ),
    "wice-dev-dev02199-claim_extraction": claims(
        "Andrew Freedman Home. Recent developments.",
        "The Andrew Freedman Home was named a New York City Designated Landmark in 1992.",
        "As of 2012, the Andrew Freedman Home serves as a daycare center and event space.",
        "No Longer Empty opened This Side of Paradise at the Andrew Freedman Home on April 4, 2012.",
        "This Side of Paradise included photography, video projections, and installations.",
        "Walter Puryear offered an Artist in Residency program after This Side of Paradise.",
        "Resident artists have included DJ Kool Herc, Aaron Lazansky, Melissa Calderón, Valarie Irizarry, and Josue Guarionex.",
        "Artists in the residency are awarded studio space and participate in group exhibitions in the Home's galleries.",
        "Resident artists exchange 20 hours of labor per month for residency benefits.",
        "Workshops are low-cost or free of charge.",
        "Workshops include art-making and music lessons.",
        "Afro-Puerto Rican drum classes are among the music lessons offered.",
        "Jose 'Dr. Drum' Ortiz offers Afro-Puerto Rican drum classes.",
    ),
}


EVIDENCE_CORRECTIONS = {
    "averitec-dev-371-evidence_selection": ([], True, "The results do not address an age-limit relaxation for Muslim candidates."),
    "averitec-dev-276-evidence_selection": ([('s1', 'contradicts', 'high')], True, "The result challenges the free-laptop claim but does not address every part of it."),
    "ragtruth-test-12520-s2-evidence_selection": ([('s1', 'context', 'medium')], True, "The passage names the nervous system but does not say it coordinates every other system."),
    "vitaminc-test-conflict-152958-evidence_selection": ([('s1', 'context', 'high'), ('s2', 'context', 'high')], True, "Both excerpts report 2015 figures rather than the claimed 2014 figure."),
    "averitec-dev-107-evidence_selection": ([('s1', 'context', 'high')], True, "Party registration does not establish whether Fauci identifies as a Democrat."),
    "fever-dev-113103-e0-evidence_selection": ([('s1', 'context', 'high')], True, "The excerpt lists authors but does not establish that they are from different continents."),
    "averitec-dev-239-evidence_selection": ([('s1', 'context', 'high'), ('s2', 'context', 'high')], True, "The results do not establish Collins's statement or connect the increase to the exploration ban."),
    "vitaminc-dev-conflict-136029-evidence_selection": ([('s1', 'supports', 'high'), ('s2', 'context', 'high')], False, None),
}


VALIDATORS = {
    "claim_extraction": validate_claim_extraction,
    "search_planning": validate_search_planning,
    "evidence_selection": validate_evidence_selection,
    "claim_evaluation": validate_claim_evaluation,
}


def corrected_gold(row: dict, decision: dict) -> dict:
    task = row["task"]
    example_id = row["example_id"]
    if task == "claim_extraction":
        return CLAIM_EXTRACTION_CORRECTIONS[example_id]
    if task == "search_planning":
        user = json.loads(row["user"])
        return {
            "claim_id": user["claim_id"],
            "tool": "web_search",
            "arguments": {"query": " ".join(user["claim_text"].split())},
        }
    if task == "evidence_selection":
        selections, needs_refinement, refinement_reason = EVIDENCE_CORRECTIONS[example_id]
        user = json.loads(row["user"])
        results = {item["source_id"]: item for item in user["search_results"]}
        evidence = []
        for source_id, stance, quality in selections:
            item = results[source_id]
            evidence.append(
                {
                    "source_id": source_id,
                    "title": item["title"],
                    "url": item["url"],
                    "excerpt": item["excerpt"],
                    "stance": stance,
                    "quality": quality,
                }
            )
        return {
            "claim_id": user["claim"]["claim_id"],
            "evidence": evidence,
            "needs_refinement": needs_refinement,
            "refinement_reason": refinement_reason,
        }
    original = json.loads(row["gold"])
    return {
        "claim_id": original["claim_id"],
        "label": "Insufficient Evidence",
        "explanation": decision["reason"],
        "source_ids": original["source_ids"],
    }


def freeze(suite_rows: list[dict], decisions: list[dict]) -> list[dict]:
    decision_by_id = {row["example_id"]: row for row in decisions}
    pending = {row["example_id"] for row in decisions if row["decision"] != "accepted"}
    expected_manual = set(CLAIM_EXTRACTION_CORRECTIONS) | set(EVIDENCE_CORRECTIONS)
    rule_based = {
        row["example_id"]
        for row in suite_rows
        if row["example_id"] in pending and row["task"] in {"search_planning", "claim_evaluation"}
    }
    if expected_manual | rule_based != pending:
        missing = pending - expected_manual - rule_based
        extra = expected_manual - pending
        raise ValueError(f"Correction coverage mismatch; missing={missing}, extra={extra}")

    frozen = []
    for row in suite_rows:
        decision = decision_by_id[row["example_id"]]
        gold = json.loads(row["gold"])
        if decision["decision"] != "accepted":
            gold = corrected_gold(row, decision)
        VALIDATORS[row["task"]](gold)
        frozen.append(
            {
                **row,
                "gold": json.dumps(gold, ensure_ascii=False),
                "review": {
                    "original_decision": decision["decision"],
                    "reviewer_mark": decision["reviewer_mark"],
                    "reason": decision["reason"],
                    "corrected": decision["decision"] != "accepted",
                    "original_gold_sha256": decision["gold_sha256"],
                },
            }
        )
    return frozen


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, default=ROOT / "runs/human-review/suite.jsonl")
    parser.add_argument("--review", type=Path, default=ROOT / "runs/human-review/review.md")
    parser.add_argument("--output", type=Path, default=ROOT / "runs/human-review/frozen_suite_v1.jsonl")
    parser.add_argument("--manifest", type=Path, default=ROOT / "runs/human-review/frozen_manifest_v1.json")
    parser.add_argument(
        "--tinker-output",
        type=Path,
        default=ROOT / "runs/human-review/frozen_tinker_eval_v1.jsonl",
    )
    args = parser.parse_args()

    suite_rows = load_jsonl(args.suite)
    entries = parse_review(args.review.read_text(encoding="utf-8"))
    decisions = build_decisions(entries, suite_rows)
    frozen = freeze(suite_rows, decisions)
    payload = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in frozen)
    args.output.write_text(payload, encoding="utf-8", newline="\n")
    tinker_rows = []
    for row in frozen:
        tinker_rows.append(
            {
                "example_id": row["example_id"],
                "task": row["task"],
                "source_dataset": row["source_dataset"],
                "source_split": "human_review_v1",
                "source_id": row["example_id"],
                "license": "inherited from source suite",
                "tags": ["human_review_v1", "frozen_evaluation"],
                "messages": [
                    {"role": "system", "content": PROMPTS[row["task"]]},
                    {"role": "user", "content": row["user"]},
                    {"role": "assistant", "content": row["gold"]},
                ],
            }
        )
    tinker_payload = "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in tinker_rows
    )
    args.tinker_output.write_text(tinker_payload, encoding="utf-8", newline="\n")
    manifest = {
        "version": 1,
        "records": len(frozen),
        "by_task": dict(sorted(Counter(row["task"] for row in frozen).items())),
        "accepted_without_change": sum(not row["review"]["corrected"] for row in frozen),
        "corrected_from_review_notes": sum(row["review"]["corrected"] for row in frozen),
        "sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
        "tinker_eval_sha256": hashlib.sha256(tinker_payload.encode("utf-8")).hexdigest(),
        "source_suite": str(args.suite.relative_to(ROOT)),
        "source_review": str(args.review.relative_to(ROOT)),
    }
    args.manifest.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
