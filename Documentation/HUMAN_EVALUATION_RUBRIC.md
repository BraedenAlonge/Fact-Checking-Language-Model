# Human Evaluation Rubric

This rubric governs the project-specific evaluation set. It applies to gold-label review, not merely to whether a model output resembles the current benchmark label.

## Review decisions

- `yes`: the complete gold output is acceptable under this rubric.
- `no`: at least one material correction is required. Record the exact defect and correct the gold output in the adjudication pass.
- `unsure`: the reviewer cannot resolve a material ambiguity from the supplied input alone. Record the ambiguity and obtain a second review.

Every `no` or `unsure` requires a reason. A set may be frozen only when every example has an adjudicated gold output and no unresolved decisions remain. Preserve the original review, corrected output, reviewer rationale, and a digest of the reviewed gold output.

## Claim extraction

Extract assertions that can be independently checked against evidence. Preserve the source wording whenever possible and include only the context needed to resolve references.

An acceptable output:

- includes every checkable assertion, including attributed statements and factual details embedded in longer prose;
- separates assertions that could receive different truth labels, while keeping tightly coupled subject-predicate details together;
- excludes questions, commands, instructions, requests, advice, predictions, slogans, creative writing, and subjective judgments unless they contain a separately checkable factual assertion;
- does not emit list numbers, fragments, or headings as claims;
- does not silently replace the subject, add specificity, or paraphrase away a material qualifier; and
- uses stable sequential claim IDs and sufficient, accurate context.

## Search planning

Judge whether the query is likely to retrieve evidence that can verify or refute the entire claim. It need not copy the claim verbatim.

An acceptable query:

- retains the entities, dates, numbers, locations, works, offices, or relationships needed to disambiguate the claim;
- does not assume the truth of a disputed premise when a neutral formulation is available;
- targets the requested fact rather than a nearby fact about the same entity;
- is concise enough for a web search while still covering the material assertion; and
- preserves a date or number when changing it would change what is being checked.

## Evidence selection

Select only supplied results that materially help determine the claim. Titles, URLs, and excerpts must be copied exactly from the supplied results.

For each selected item:

- `supports` means the excerpt directly entails a material part of the claim;
- `contradicts` means the excerpt directly conflicts with a material part of the claim;
- `context` means it is relevant but does not itself settle a material part;
- quality reflects the source and excerpt actually supplied, not the reputation of an imagined parent page; and
- `needs_refinement` is true when the selected material cannot settle the whole claim, is ambiguous, conflicts, or omits a material part.

Do not infer facts absent from the excerpt. A related topic is not evidence for the claim. Conflicting sources should remain visible and normally trigger refinement.

## Claim evaluation

Use `Supported` only when the supplied evidence establishes every material part of the claim. Use `Contradicted` when the evidence directly establishes that a material part is false. Otherwise use `Insufficient Evidence`.

The explanation must accurately describe what the cited excerpts establish. Cite only source IDs that contribute to the decision. Do not use outside knowledge or unstated context. When supplied sources conflict and the conflict cannot be resolved from source quality or scope, use `Insufficient Evidence` and explain the conflict.

Absence of an observed effect is not automatically proof of the opposite claim. Likewise, evidence about a broader or narrower population, place, date, or entity does not settle the stated scope unless the relationship is explicit.

## Source independence and attribution

Source independence is based on editorial control and reporting lineage, not merely on different domains or URLs.

- Wikipedia and Simple English Wikipedia are one editorial family and count as one source for corroboration.
- Syndicated copies, mirrors, press-release rewrites, and articles that cite the same underlying report count as one lineage.
- A primary source and independent reporting about it may count separately only when the reporting adds independent verification.
- When independence is unclear, treat the sources as related and record the uncertainty.

Attribution must match the evidence. Evidence that Gustave Eiffel's company designed the Eiffel Tower supports company-level attribution; by itself it does not support the stronger personal claim that Gustave Eiffel designed it. Unless an excerpt explicitly attributes the design to him, that personal-authorship claim is `Insufficient Evidence`.

## Adjudication and freezing

1. A second reviewer resolves every `unsure` and checks every proposed correction for a `no`.
2. Corrections change only the fields needed to satisfy the rubric and include a written reason.
3. Re-run structural validation and regenerate the gold-output digest after corrections.
4. Assign a version and freeze the suite before running checkpoint comparisons.
5. Never edit a frozen version in place; create a new version with a change log.
