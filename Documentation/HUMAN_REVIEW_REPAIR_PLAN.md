# Human-Review-Guided Data Repair Plan

## Purpose

The 96-example human review exposed systematic defects in several public-source conversions. These repairs change general source/task rules; no reviewed evaluation output is copied into training. The reviewed examples remain isolated for final checkpoint evaluation.

## Review findings used

- Claim extraction: 5 of 6 reviewed WiCE labels required changes because WiCE subclaims do not exhaustively identify every factual assertion in the supplied passage.
- Search planning: all 8 reviewed AVeriTeC targets and 6 of 8 FEVEROUS targets lost material entities, dates, or scope.
- Evidence selection: 4 of 6 reviewed AVeriTeC labels required changes because all answer snippets had been assigned `context`, even when an excerpt supported or contradicted the claim.
- Claim evaluation errors were more dispersed across AVeriTeC, SciFact, VitaminC, and WiCE. Those sources remain available for this iteration; their corrected reviewed examples belong in the frozen evaluation set, not the training set.

## Converter repairs

1. Exclude WiCE from claim extraction while retaining its evidence-selection and claim-evaluation records.
2. Replace AVeriTeC annotated subquestions with one complete, claim-preserving search target per claim.
3. Replace FEVEROUS annotator-operation queries with one complete, claim-preserving search target per claim.
4. Use the same conservative claim-preserving target for FreshQA and ClaimDecomp.
5. Exclude AVeriTeC from evidence selection while retaining its claim-evaluation records.

These changes favor recall and faithful preservation over artificially concise queries. Query refinement remains available at runtime.

## Rebuilt pilot

The deterministic source-balanced pilot was regenerated with seed `5870`.

| Split | Records | Per task | SHA-256 |
| --- | ---: | ---: | --- |
| Train | 10,000 | 2,500 | `0ff570c1c453f22d5c3b78904833f81a3a6fac497919c242cc5dc8a3e1288d45` |
| Eval | 1,000 | 250 | `0483ce6aebdfac884434502a550dbdab1fc744329cc162c0ab1fad7be9ad2e1f` |

Audit results:

- exact train/eval message overlap: `0`
- task/source/split/source-ID overlap: `0`
- evidence excerpt copy mismatches: `0`
- numeric search-target omission rate: `0.0%`
- training search targets with three words or fewer: `1 / 2,500`

## Completed training run

- Model: `Qwen/Qwen3.5-4B`
- Renderer: `qwen3_5_disable_thinking`
- LoRA rank: `16`
- Batch size: `16`
- Maximum steps: `625`
- Learning rate: `1e-4`
- Evaluation interval: `100` steps
- Checkpoint interval: `100` steps
- Training tokens: `4,174,717`
- Estimated one-epoch training cost: `$3.0768` before evaluation, storage, taxes, credits, or pricing changes

The approved run completed all 625 steps in Tinker session `fc30f84f-8c0f-5eaa-9929-0c466f9eff93`. Step 400 was selected by held-out NLL and evaluated on the frozen suite. Results are in `Documentation/FINAL_PROTOTYPE_EVALUATION.md`.

## Required sequence

1. **Complete:** the human reviewers' `no` and `unsure` notes were converted into corrected, machine-readable gold outputs and frozen as evaluation suite v1. It contains 96 records, has no overlap with the repaired training pilot, and has SHA-256 `faae154a7fb8c39abaa6734cb34e8de298f98cb497862b490b06d03767f8e9bb`.
2. **Complete:** launch the repaired pilot after explicit approval of the estimated cost.
3. **Complete:** select a checkpoint using the separate pilot eval split, not the human-reviewed final suite.
4. **Complete:** evaluate the selected checkpoint once against the frozen human-reviewed suite and publish task metrics plus error categories.
