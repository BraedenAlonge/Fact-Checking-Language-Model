# Benchmark v2, Extraction Rescoring and Balanced-Model Candidate

Date: 2026-12-07

## Summary

- The `0.29` claim-extraction score is an exact-string metric. The human-reviewed gold rewords many claims, so even a faithful extraction rarely matches character for character. Content-based rescoring of the saved predictions puts step 400 at **0.82 F1 (precision 0.97)** on the frozen suite.
- The v1 end-to-end benchmark could not rank models. Its headline ignored false claims. Benchmark v2 adds precision, labelled non-claims, harder passages and decoy documents.
- No checkpoint is clearly better balanced than step 400. The "balanced" first-repair step-200 result came from the pre-review benchmark, whose gold labels were later corrected. That checkpoint has also expired.
- Step 400's remaining extraction weakness is **under-splitting dense sentences**, not extracting non-claims. A new candidate training set targets that weakness and the `Insufficient Evidence` verdict errors. It is built and audited but **not trained**.

## Extraction rescoring

`scripts/claim_matching.py` defines a boundary-tolerant match:

- A gold claim is covered when related predictions contain at least 70% of its content words and every number it states.
- A predicted claim is valid when it substantially overlaps a gold claim and its remaining words come from the source text.
- A prediction that contains three or more complete gold claims is marked *merged* and earns no recall. The rubric requires splitting assertions that could receive different verdicts.

`scripts/rescore_extraction.py` applies this match to the saved predictions in `runs/eval-all-models-20261207/` with no API calls. It writes `extraction-content-scores.csv`. The `_rubric_clean` suites exclude `factcheck_bench-eval-152`, whose accepted gold lists nosebleed instructions and bare list numbers as 17 claims. That conflicts with the rubric. The frozen suite itself is unchanged.

Frozen suite, original runtime prompt, rubric-clean (23 cases, 102 gold claims):

| Model | Exact F1 | Content P | Content R | Content F1 | No-claim |
| --- | ---: | ---: | ---: | ---: | ---: |
| first_pilot_final | 0.464 | 0.654 | 0.500 | 0.567 | 0/6 |
| first_repair_final | 0.234 | 0.765 | 0.431 | 0.552 | 3/6 |
| human_review step 300 | 0.330 | 0.910 | 0.706 | 0.795 | 5/6 |
| **human_review step 400** | 0.291 | **0.968** | 0.716 | 0.823 | **6/6** |
| human_review step 500 | 0.302 | 0.903 | 0.755 | 0.822 | 5/6 |
| human_review step 600 / final | 0.302 | 0.952 | **0.765** | **0.848** | 5/6 |
| extraction_repair (any step) | 0.000 | — | 0.000 | 0.000 | 6/6 |

The extraction-repair checkpoints return the wrong schema under the runtime prompt. With their training prompt, step 600 reaches 0.827 content F1.

This metric approximates content agreement; it does not replace human review. Differences of about 0.03 are within noise on 23 cases.

### What step 400 still gets wrong

Most missed gold claims come from long WiCE sentences that step 400 copies whole. For example, it returns *"she appeared in more than 40 films but did not receive acclaim … until she starred in Dancing Queen (2012), with one review calling her 'the standout' …"* as one claim. The gold splits it into three checkable claims. Precision is already high. Recall on dense sentences is the gap.

## End-to-end benchmark v2

`tests/fixtures/pipeline_eval_v2.json` has 18 passages and 38 gold claims (20 Supported, 9 Contradicted, 9 Insufficient Evidence). v1 had 9 passages, 14 claims and only 2 Insufficient Evidence. The nine v1 passages are kept, with their non-claims labelled. The nine new passages add:

- long passages mixing claims with opinions, advice and predictions;
- compound sentences whose parts receive different verdicts;
- decoy documents that share entities with a gold source but report another year, place or vehicle;
- scope, attribution, conflicting-source and negation cases; and
- a creative-request passage with no claims.

A test confirms that every accepted source can be retrieved for its claim.

`scripts/evaluate_pipeline.py` now reports `end_to_end_f1`:

- **Recall** is the share of gold claims resolved correctly: right verdict plus an accepted citation, or a correct abstention when no source exists.
- **Precision** is the same count divided by every emitted claim, so non-claims, duplicates and invented claims all lower it.

Reworded claims receive *fuzzy* credit only when they state exactly the same numbers. The report also gives extraction F1, non-claim outputs and recall per gold label.

Rescoring the saved v1 runs under the new scoring separates models that previously tied at 12/14:

| Model | Old score | v2-scored F1 | Non-claims emitted |
| --- | ---: | ---: | ---: |
| first_pilot_final | 12/14 | 0.571 | 14 |
| first_repair_final | 11/14 | 0.629 | 7 |
| human_review step 300 | 12/14 | 0.750 | 4 |
| human_review step 400 | 12/14 | 0.750 | 4 |
| human_review step 600 | 11/14 | 0.667 | 5 |

No model has been run on the v2 passages yet. That requires paid Tinker sampling:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_all_models.py --output runs\eval-all-models-v2
```

Add `--execute` after reviewing the plan.

## Curated extraction data

Two converters were added to `scripts/build_factcheck_data.py`. Both use official training splits only:

1. **`wice_decomposition`** pairs each WiCE training sentence with its annotated subclaims, an average of 2.75 per sentence. WiCE had been removed as passage-level gold because its subclaims cover one sentence, not the passage. With the single sentence as input, the subclaims are exhaustive. The converter repairs decoding artifacts and drops decompositions that introduce names absent from the sentence. Of 1,260 sentences, 1,161 remain: 1,044 for training and 117 for development. The frozen WiCE cases come from dev and test.
2. **`claimbuster_passage`** composes three to six debate sentences that mix check-worthy claims (label 1) with non-factual sentences (label 2), with the claims listed verbatim. Label 0 and first-person promises are excluded. ClaimBuster's stable hash split is preserved, so no sentence crosses train and eval. The result is 2,192 training and 271 development passages.

`--extraction-only` rebuilds only the extraction files. Every pre-existing extraction row was verified byte-identical after the rebuild.

## Balanced candidate pilot

```powershell
.\.venv\Scripts\python.exe scripts\prepare_tinker_data.py `
  --out-dir data\tinker\balanced-candidate `
  --exclude-ids runs\human-review\frozen_suite_v1.jsonl `
  --stratify-verdicts --runtime-prompt-share 0.5
.\.venv\Scripts\python.exe scripts\audit_tinker_pilot.py --dir data\tinker\balanced-candidate
```

The candidate differs from the human-review pilot in four ways:

- **Extraction sources:** roughly equal shares of ClaimBuster, ClaimBuster passages, FActScore, RAGTruth summaries, WiCE decomposition and FELM.
- **Verdict balance:** claim evaluation is stratified by source and gold label. Labels change from 1,218 / 569 / 713 (Supported / Contradicted / Insufficient Evidence) to 868 / 763 / 869, which targets the all-`Insufficient Evidence` error pattern.
- **Prompt robustness:** half of the extraction rows use the deployed runtime prompt and half use the revised span prompt. The previous repair failed because it was trained on one prompt and deployed with the other.
- **Frozen isolation:** all 96 frozen IDs are excluded from training and development. The extraction-repair run had 18 frozen IDs in its selection sample.

Audit results:

- zero exact or source-ID overlap between train and development;
- zero evidence-copy mismatches;
- zero numeric query omissions;
- no records over 8,192 tokens; and
- 4,193,268 training tokens.

Hashes:

- train: `f879ca76a381b83ab30ff3b377354a53afa8a47df309533683c65ba50af98485`
- eval: `66b77dba142f2bfbc07c1efc7711c8938edbcc2b50443c56789e3357eb855351`

At the recorded `$0.737` per million training tokens, one epoch is about **$3.09**. With periodic evaluation, a full run is expected to cost about $3.6–3.8 before credits.

Known limitation: modal-verb claims make up 5.9% of extraction targets, up from 1.3%. They come mostly from attributed statements in RAGTruth news summaries ("officials said X may …"). Those statements are checkable, but a human spot check is worthwhile.

### Training run

```powershell
.\.venv\Scripts\python.exe scripts\train_tinker_sft.py `
  --train-file data\tinker\balanced-candidate\pilot_train.jsonl `
  --eval-file data\tinker\balanced-candidate\pilot_eval.jsonl `
  --max-steps 625 --eval-every 100 --save-every 100 --execute
```

Acceptance criteria versus step 400:

- **Shortlisting:** select checkpoints on the candidate development split.
- **Frozen suite:** content F1 and recall improve; no-claim stays at least 5/6; verdict accuracy, search F1 and evidence F1 do not regress.
- **Benchmark v2:** end-to-end F1 improves, especially Insufficient Evidence recall.
- **Prompts:** report results under both extraction prompts.

## Results (2026-12-07)

Tinker session `af4f51e4-dc1c-5ba4-9291-9b82cf05a4cd` completed all 625 steps. Logs and checkpoints are in `runs/qwen35-4b-balanced-candidate-20261207/`. Held-out NLL on the candidate development split:

| Step | 0 | 100 | 200 | 300 | 400 | 500 | 600 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NLL | 0.874 | 0.089 | 0.075 | **0.069** | 0.082 | 0.078 | 0.077 |

This development split differs from earlier runs', so these values are not comparable across runs.

`scripts/evaluate_all_models.py --task-models balanced_candidate` ran every available model (25 variants) on benchmark v2. It also ran the four task suites for the seven new checkpoints only; the older models' task results come from `runs/eval-all-models-20261207/`. There were no sampling errors. Results are in `runs/eval-all-models-v2-20261207/`, and the combined table is `all-metrics-v2.csv`.

### Task suites (frozen suite; extraction content-scored and rubric-clean)

| Model | Extraction F1 | P | R | No-claim | Search | Evidence | Verdict | Dev verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| human_review step 400 (previous default) | 0.82 | **0.97** | 0.72 | **6/6** | 0.87 | 0.97 | 0.75 | 0.75 |
| human_review step 600 | 0.85 | 0.95 | 0.76 | 5/6 | 0.87 | 0.97 | 0.75 | 0.79 |
| **balanced step 200 (new default)** | 0.83 | 0.92 | 0.75 | 5/6 | 0.87 | 0.97 | 0.71 | 0.71 |
| balanced step 300 | **0.86** | 0.96 | **0.77** | 5/6 | 0.87 | 0.97 | 0.75 | **0.83** |
| balanced steps 400–final | 0.78–0.80 | 0.81 | 0.75 | 3–4/6 | 0.87 | 0.97 | 0.71–0.75 | 0.75–0.83 |

### Benchmark v2 (18 passages, 38 gold claims)

| Model | E2E F1 | Resolved | Non-claims emitted | Supported | Contradicted | Insufficient |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **balanced step 200** | **0.62** | 24/38 | 5 | 0.75 | 0.67 | 0.33 |
| first_repair_final | 0.60 | 27/38 | 14 | 0.85 | 0.78 | 0.33 |
| balanced step 400 | 0.55 | 21/38 | 4 | 0.75 | 0.33 | 0.33 |
| balanced step 300 | 0.54 | 21/38 | 6 | 0.70 | 0.56 | 0.22 |
| human_review step 300 | 0.53 | 21/38 | 8 | 0.70 | 0.33 | 0.44 |
| first_pilot_final | 0.52 | 25/38 | 24 | 0.70 | 0.89 | 0.33 |
| human_review step 400 | 0.51 | 20/38 | 8 | 0.70 | 0.33 | 0.33 |
| human_review step 600 / final | 0.48 | 19/38 | 9 | 0.65 | 0.33 | 0.33 |
| extraction_repair, best (step 200) | 0.44 | 14/38 | 6 | 0.50 | 0.22 | 0.22 |

Base, smoke and extraction_repair step 100 resolve no claims.

### Decision

The project owner selected **balanced step 200** as the runtime default because it had the best end-to-end result. Compared with the previous default it:

- resolves 24 rather than 20 of 38 claims;
- emits fewer non-claims (5 rather than 8); and
- improves Contradicted recall from 0.33 to 0.67.

Its frozen verdict accuracy is lower (0.71 against 0.75), and it fails one no-claim case. Balanced step 300 is the strongest alternative on the task suites. The margins are small: one claim is about 2.6 points on v2, and each task has 24 frozen cases.

### Remaining failure modes

- **Insufficient Evidence is not solved.** No model resolves more than 4 of 9 such claims, and verdict stratification did not raise it. Typical errors:
  - calling a claim Supported when two sources conflict;
  - treating a weekend-only survey as evidence about all visitors; and
  - calling a person-attribution claim Contradicted when the source names only the firm.
- **Decoy documents mislead every model.** The bus report is cited for a tram claim, and the 2021 exhibition for a 2019 claim.
- **Long mixed passages revert to copying sentences.** On the seven-sentence harbour passage, the previous default and balanced step 300 emit every sentence verbatim, including four opinions or predictions, and leave the compound sentences unsplit: 0 of 6 claims resolved. The scorer requires compound sentences to be split, as the rubric does, so unsplit but true compound claims receive no credit. Partial credit for that case would be a reasonable scoring refinement.

Next data work should target scope, attribution and conflicting-source Insufficient Evidence cases, and long passages that mix claims with opinions.
