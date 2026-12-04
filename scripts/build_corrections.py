"""Build runs/human-review/corrections.{jsonl,md} from the review reasons (DRAFT).

Each correction starts from the item's original gold (runs/human-review/suite.jsonl)
and changes only what the reviewer's reason calls for. Evidence fields (title, url,
excerpt) are carried over from the gold unchanged so copy scoring stays exact.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HR = ROOT / "runs/human-review"


def claims(context: str, texts: list[str]) -> dict:
    return {"claims": [{"claim_id": f"c{i}", "claim_text": t, "context": context}
                       for i, t in enumerate(texts, 1)]}


def query(q: str) -> dict:
    return {"claim_id": "c1", "tool": "web_search", "arguments": {"query": q}}


def evidence(gold: dict, changes: dict, needs: bool, reason: str | None) -> dict:
    out = copy.deepcopy(gold)
    for item in out["evidence"]:
        item.update(changes.get(item["source_id"], {}))
    out["needs_refinement"] = needs
    out["refinement_reason"] = reason
    return out


def verdict(label: str, explanation: str, ids: list[str]) -> dict:
    return {"claim_id": "c1", "label": label, "explanation": explanation, "source_ids": ids}


FLAGS = {
    "factcheck_bench-eval-2642-claim_extraction":
        "Reviewer marked 'Unsure, mostly yes'. I chose to extract the one checkable sentence "
        "(scientific evidence on fossil fuels' harm). Keeping {\"claims\": []} is also defensible.",
    "scifact-dev-743-claim_evaluation":
        "Reviewer marked unsure. Chose Insufficient Evidence: the excerpt does not name the outcome, "
        "and 'no effect was found' is not a direct conflict under the task's rule.",
    "vitaminc-dev-5ed50881c9e77c000848e5ab_1-claim_evaluation":
        "Reviewer said the evidence does not support the claim but did not name a label. "
        "Chose Insufficient Evidence over Contradicted (the 'possible name' wording is not a reliable direct conflict).",
}


def corrections(g: dict) -> dict:
    """g maps example_id -> original gold object."""
    return {
        # ---- claim extraction
        "wice-test-test03508-claim_extraction": claims("Neil Bush. Personal life.", [
            "Neil Bush was married to Sharon Bush for 23 years.",
            "Sharon Bush was born on May 19, 1952.",
            "Neil and Sharon Bush have three children.",
            "Lauren Pierce Bush was born on June 25, 1984.",
            "Pierce Mallon Bush was born on March 11, 1986.",
            "Ashley Walker Bush was born on February 7, 1989.",
            "Neil and Sharon Bush divorced in April 2003.",
            "Neil Bush's divorce deposition gained public attention.",
            "In his divorce deposition, Neil Bush admitted to several sexual encounters in Thailand and Hong Kong.",
            "Sharon gained custody of their minor child Ashley.",
            "Ashley was estranged from her father for a while.",
        ]),
        "wice-dev-dev01662-claim_extraction": claims("Wewoka, Oklahoma. Culture.:Museums.", [
            "The Seminole National Museum opened in 1974.",
            "The Seminole National Museum opened after about ten years of planning by the Seminole community in Oklahoma.",
            "The museum is housed in a native stone building that initially served as the Wewoka Community Center.",
            "The museum building was built by the Works Progress Administration (WPA) in 1934.",
            "The museum operates as a non-profit organization.",
            "The museum does not charge an admission fee to visitors.",
            "The museum building has expanded from 1,800 square feet to 4,000 square feet.",
            "The museum includes display space, a research library, an arts and crafts center, an art gallery, a small office and a gift shop.",
            "The museum offers educational courses on site and on the road, in Oklahoma and in other parts of the United States.",
            "The museum estimates that it has had over half a million visitors.",
            "The museum has had visitors from every state in the U.S.",
            "The museum has had visitors from over 100 other countries.",
        ]),
        "factcheck_bench-eval-179-claim_extraction": {"claims": []},
        "wice-dev-dev02478-claim_extraction": claims("Ray Park. Career.", [
            "The teaser trailer for \"Descendants\" premiered at ComiCon 2007.",
            "\"Descendants\" is a comic book adaptation based on an independent comic by writer Joey Andrade.",
            "Park appeared as Edgar in the fourth season of the television series \"Heroes\".",
            "Park was part of the motion capture team of the 2008 James Bond video game adaptation of \"Quantum of Solace\".",
            "In the film \"Hellbinders\", Park plays a soulless mercenary.",
            "Johnny Yong Bosch plays an elite assassin in \"Hellbinders\".",
            "On 26 February 2010, Park narrated the introduction of The FireBreather, a car from Classic Design Concepts, at Detroit Autorama 2010.",
            "The FireBreather appears in Park's supernatural thriller \"Jinn\".",
            "In 2011, Park guest starred in the TV series \"Nikita\" as the London Guardian, Brendan.",
            "Park reprised his role as Darth Maul in \"Solo: A Star Wars Story\" (2018).",
            "Sam Witwer provided the voice of Darth Maul in \"Solo: A Star Wars Story\".",
            g["wice-dev-dev02478-claim_extraction"]["claims"][0]["claim_text"],
            g["wice-dev-dev02478-claim_extraction"]["claims"][1]["claim_text"],
        ]),
        "factcheck_bench-eval-2642-claim_extraction": claims(
            "How does the author make the following statement persuasive? We should invest in renewable energy sources to reduce our reliance on fossil fuels.",
            ["Scientific evidence shows that fossil fuels have negative effects on the environment and human health."]),
        "wice-test-test04456-claim_extraction": claims("Ra Mi-ran. Career.", [
            "Ra Mi-ran made her film debut in \"Lady Vengeance\" (2005).",
            "Before her film debut, Ra Mi-ran spent years acting in theatre.",
            "Ra Mi-ran appeared in more than 40 films before starring in \"Dancing Queen\" (2012).",
            "Ra Mi-ran did not receive acclaim or public recognition until she starred in \"Dancing Queen\" (2012).",
            "One review called Ra Mi-ran \"the standout\" in \"Dancing Queen\" as the protagonist's best friend and hairdresser.",
            "Ra Mi-ran won Best Supporting Actress at the 34th Blue Dragon Film Awards for playing a young boy's mother in Lee Joon-ik's \"Hope\" (2013).",
            "Ra Mi-ran won Best Supporting Actress at the 52nd Baeksang Arts Awards for \"The Himalayas\" (2015).",
            "Ra Mi-ran was noted as a scene stealer in the cable drama \"Reply 1988\" (2015).",
            "Ra Mi-ran played a North Korean defector in the leading role of Jeon Kyu-hwan's indie film \"Dance Town\" (2011).",
            "\"Variety\" called Ra Mi-ran's performance in \"Dance Town\" \"riveting\" and \"a landmark performance\".",
            g["wice-test-test04456-claim_extraction"]["claims"][0]["claim_text"],
            g["wice-test-test04456-claim_extraction"]["claims"][1]["claim_text"],
        ]),
        "factcheck_bench-eval-240-claim_extraction": {"claims": [
            c for c in g["factcheck_bench-eval-240-claim_extraction"]["claims"] if c["claim_id"] in ("c1", "c3")]},
        "wice-dev-dev02199-claim_extraction": claims("Andrew Freedman Home. Recent developments.", [
            "The Andrew Freedman Home was named a New York City Designated Landmark in 1992.",
            "As of 2012, the Andrew Freedman Home serves as a daycare center and event space.",
            "On April 4, 2012, No Longer Empty opened \"This Side of Paradise\", an exhibition of artworks including photography, video projections and installations.",
            "Photographer Sylvia Plachy and graffiti artist Daze showed work in \"This Side of Paradise\".",
            "Since \"This Side of Paradise\", Andrew Freedman Home Director Walter Puryear has offered an Artist In Residency program.",
            "Resident artists have included DJ Kool Herc, Aaron Lazansky, Melissa Calderón, Valarie Irizarry and Josue Guarionex.",
            "AFH | AIR artists are awarded studio space and participate in group exhibitions in the Home's galleries.",
            "AIR artists offer workshops to the local Bronx community, exchanging 20 hours of labor per month for AIR benefits.",
            "Workshops are low-cost or free-of-charge.",
            "Workshops include art-making and music lessons.",
            "One type of music lesson offered is Afro-Puerto Rican drum classes.",
            "Jose \"Dr. Drum\" Ortiz offers Afro-Puerto Rican drum classes.",
        ]),
        # ---- search planning
        "freshqa-DEV-531-search_planning": query("GitHub repository with the most stars 2026 sindresorhus/awesome"),
        "averitec-dev-273-q0-search_planning": query("George Soros U-Haul antifa shields weapons black bloc protesters Louisville September 2020"),
        "feverous-dev-1804-q1-search_planning": query("Jacques Cochereau haute-contre Tancrède sage enchanter warrior Gabriel-Vincent Thévenard Saracen leader"),
        "averitec-dev-415-q3-search_planning": query("Raj Thackeray tweet Kangana Ranaut grand welcome Mumbai 9 September 2020"),
        "averitec-dev-348-q1-search_planning": query("wildfires Mexico Canada September 2020"),
        "feverous-dev-35878-q0-search_planning": query("Maidstone FC rugby union club Maidstone London 2 South league"),
        "averitec-dev-157-q1-search_planning": query("Richard A. Rothschild patent coronavirus test filed 2015"),
        "freshqa-TEST-390-search_planning": query("ATP men's singles world number one 2026 Jannik Sinner"),
        "averitec-dev-238-q2-search_planning": query("New Zealand police officer numbers during Judith Collins police minister tenure"),
        "feverous-dev-14654-q0-search_planning": query("Chris Cornell discography studio albums Scream US chart peak"),
        "averitec-dev-332-q2-search_planning": query("Kim Martin Morrow Netflix CEO charged 15 counts child pornography 31,000 files"),
        "feverous-dev-128-q1-search_planning": query("Rimma Ivanova teacher nurse Russian army 1915 Order of St. George Fourth Class"),
        "averitec-dev-335-q1-search_planning": query("Kangana Ranaut forced to vote for Shiv Sena BJP alliance"),
        "feverous-dev-23637-q1-search_planning": query("Kathy Mattea discography A Collection of Hits peak position"),
        "averitec-dev-489-q0-search_planning": query("Kenosha police let Kyle Rittenhouse walk away after shooting protesters"),
        "feverous-dev-10021-q0-search_planning": query("Odelay 200th Rolling Stone 100 Greatest Albums of 1985-2005"),
        # ---- evidence selection
        "averitec-dev-371-evidence_selection": evidence(
            g["averitec-dev-371-evidence_selection"], {"s2": {"quality": "low"}}, True,
            "Neither result addresses an age-limit relaxation for Muslim candidates."),
        "averitec-dev-276-evidence_selection": evidence(
            g["averitec-dev-276-evidence_selection"], {"s1": {"stance": "contradicts"}}, True,
            "The excerpt is brief and does not address the rest of the claim."),
        "ragtruth-test-12520-s2-evidence_selection": evidence(
            g["ragtruth-test-12520-s2-evidence_selection"], {"s1": {"stance": "context"}}, True,
            "The passages never say the nervous system coordinates the other systems."),
        "vitaminc-test-conflict-152958-evidence_selection": evidence(
            g["vitaminc-test-conflict-152958-evidence_selection"], {"s1": {"stance": "context"}}, True,
            "The results give 2015 figures, not 2014."),
        "averitec-dev-107-evidence_selection": evidence(
            g["averitec-dev-107-evidence_selection"], {}, True,
            "Party registration does not show whether Fauci identifies as a Democrat."),
        "fever-dev-113103-e0-evidence_selection": evidence(
            g["fever-dev-113103-e0-evidence_selection"], {"s1": {"stance": "context"}}, True,
            "The excerpt lists the authors but not their continents."),
        "averitec-dev-239-evidence_selection": evidence(
            g["averitec-dev-239-evidence_selection"], {}, True,
            "Neither result shows what Collins said or links the coal increase to the exploration ban."),
        "vitaminc-dev-conflict-136029-evidence_selection": evidence(
            g["vitaminc-dev-conflict-136029-evidence_selection"], {"s2": {"stance": "context"}}, False, None),
        # ---- claim evaluation
        "averitec-dev-226-claim_evaluation": verdict(
            "Insufficient Evidence",
            "The evidence describes how DC sends ballots and how signatures are checked, and says mail-ballot fraud is not widespread, "
            "but nothing directly addresses fraud from ballots sent to previous DC tenants.",
            ["s1", "s3", "s5"]),
        "vitaminc-dev-5ed50881c9e77c000848e5ab_1-claim_evaluation": verdict(
            "Insufficient Evidence",
            "s1 describes Kellogg's as a possible name for a company in Battle Creek, which does not show that Kellogg's is only an idea.",
            ["s1"]),
        "wice-test-test02178-claim_evaluation": verdict(
            "Insufficient Evidence",
            "s2 supports the 1990 rename from Satellite Tour to Challenge Tour, but neither excerpt says the tour was introduced in 1986.",
            ["s1", "s2"]),
        "scifact-dev-1202-claim_evaluation": verdict(
            "Insufficient Evidence",
            "s5 says granuloma centers have a pro-inflammatory environment, but not that the center induces that response or anything about an immune cell.",
            ["s5"]),
        "vitaminc-test-5ebe6f2fc9e77c000840810e_3-claim_evaluation": verdict(
            "Insufficient Evidence",
            "s1 says the Hooligans will guard the secret of dragons; it never mentions Berkians, so it neither confirms nor directly conflicts with the claim.",
            ["s1"]),
        "scifact-dev-743-claim_evaluation": verdict(
            "Insufficient Evidence",
            "s9 reports no effect of previous macrolide use but does not name the outcome measured, so it does not directly settle the claim.",
            ["s9"]),
    }


def main() -> None:
    suite = {json.loads(l)["example_id"]: json.loads(l)
             for l in (HR / "suite.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    review = (HR / "review.md").read_text(encoding="utf-8")
    entries = []
    for m in re.finditer(r"^## (\d+)\. (\S+)\n\nMark: *([^\n]*)\n\nReason:(.*?)\n\n\*\*", review, re.M | re.S):
        if not m.group(3).strip().lower().startswith("yes"):
            entries.append((int(m.group(1)), m.group(2), m.group(3).strip(), m.group(4).strip()))
    gold = {i: json.loads(suite[i]["gold"]) for _, i, _, _ in entries}
    fixes = corrections(gold)
    ids = [i for _, i, _, _ in entries]
    assert sorted(ids) == sorted(fixes), (set(ids) ^ set(fixes))

    with (HR / "corrections.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        for _, i, _, _ in entries:
            fh.write(json.dumps({"example_id": i, "expected": fixes[i]}, ensure_ascii=False) + "\n")

    md = ["# DRAFT: corrected gold answers (for Max to check)", "",
          "Written by Claude from each item's review reason in `review.md`. Nothing here is final until checked.",
          "Machine-readable copy: `corrections.jsonl` (example_id + corrected expected output, same schema as the gold).",
          "Items flagged **CHECK** are judgment calls (the 2 unsure items and one label the reason did not name).", ""]
    for n, i, mark, reason in entries:
        task = suite[i]["task"]
        md += ["---", "", f"## {n}. {i}" + ("  **CHECK**" if i in FLAGS else ""), "",
               f"Review mark: {mark}", "", f"Reason: {reason}", ""]
        if i in FLAGS:
            md += [f"**Flag:** {FLAGS[i]}", ""]
        old, new = gold[i], fixes[i]
        if task == "claim_extraction":
            md += ["**Old claims**", ""] + ([f"- {c['claim_text']}" for c in old["claims"]] or ["- (none)"])
            md += ["", "**New claims**", ""] + ([f"- {c['claim_text']}" for c in new["claims"]] or ["- (none)"])
        elif task == "search_planning":
            md += [f"**Old query:** {old['arguments']['query']}", "", f"**New query:** {new['arguments']['query']}"]
        elif task == "evidence_selection":
            for label, obj in (("Old", old), ("New", new)):
                md += [f"**{label}:** " + "; ".join(f"{e['source_id']} {e['stance']}/{e['quality']}" for e in obj["evidence"])
                       + f"; needs_refinement={str(obj['needs_refinement']).lower()}"
                       + (f" ({obj['refinement_reason']})" if obj["refinement_reason"] else ""), ""]
        else:
            md += [f"**Old:** {old['label']} (sources {', '.join(old['source_ids'])})", "",
                   f"**New:** {new['label']} (sources {', '.join(new['source_ids'])}): {new['explanation']}"]
        md.append("")
    (HR / "corrections.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(f"{len(entries)} corrections written")


if __name__ == "__main__":
    main()
