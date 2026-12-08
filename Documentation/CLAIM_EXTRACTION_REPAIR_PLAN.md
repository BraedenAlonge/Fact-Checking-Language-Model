# Claim-Extraction Repair Candidate

Date prepared: 2026-12-07

## Why the reported score is low

The selected step-400 checkpoint scored `0.2911` exact-text claim micro-F1 on the frozen 24-example extraction slice. This metric requires the complete normalized claim text to match a gold claim exactly; a reasonable paraphrase or different boundary receives no partial credit.

The errors are concentrated:

- all six no-claim inputs were handled correctly;
- four of six RAGTruth cases had exact claim sets;
- the six long WiCE passages contributed 54 false-positive and 55 false-negative exact strings; and
- one accepted FactCheck-Bench case contains advice plus standalone list-number fragments as gold claims even though the written rubric excludes instructions and fragments.

The frozen suite is not changed. Its inconsistencies remain documented limitations rather than training material.

## Training defect found

The previous pilot contained 493 FActScore biographies with 14,525 target claims. Only 52 of those targets (`0.36%`) were exact spans from the input. FActScore's human atomic facts rewrite one sentence into many short propositions. Across the complete previous extraction pilot, only about `8.3%` of positive targets were exact input spans.

That conversion directly conflicts with the project rubric, which asks for source wording where possible and keeps tightly coupled details together. It also teaches the model to over-split long prose.

## Candidate repair

The converter now:

1. turns FActScore biographies into exhaustive, source-preserving sentence claims instead of paraphrased atomic facts;
2. adds official-train-split RAGTruth news summaries as source-preserving long-form extraction examples;
3. reserves stable 10% extraction-only development holdouts for both sources;
4. strengthens the training prompt to scan the entire input, preserve contiguous wording, keep tightly coupled details together, and exclude questions, advice, instructions, list markers, and fragments; and
5. leaves the deployed runtime prompt and frozen evaluation suite unchanged until a replacement checkpoint is validated.

## Candidate pilot audit

The deterministic pilot remains 10,000 training and 1,000 development records, with 2,500/250 per task.

| Signal | Previous pilot | Candidate pilot |
| --- | ---: | ---: |
| Exact-input-span rate for positive extraction targets | about 8.3% | 97.09% |
| Empty extraction outputs in training | 627 | 626 |
| Long-form RAGTruth summary training rows | 0 | 940 |
| Long-form FActScore training rows | 493 | 498 |
| Long-form extraction development rows | 0 | 117 |
| Exact train/development message overlap | 0 | 0 |
| Task/source/split/source-ID overlap | 0 | 0 |

Candidate hashes:

- train: `978afd205b6aad5dce45eed39badb1302fdb40844078141809b7e88e6134dee8`
- eval: `78b3c2e9226f69f33e017fb954427e51afb868977473f09ff7a37d07e4d2337a`

The training pilot contains 4,304,110 tokens with no 8,192-token overflow. At the recorded `$0.737` per million training tokens, one epoch is estimated at `$3.1721` before periodic evaluation, sampling, storage, credits, taxes, or pricing changes. A comparable full run is expected to be approximately `$3.6-$3.8` before those adjustments.

## Validation sequence

1. Train the same `Qwen/Qwen3.5-4B`, rank-16, one-epoch configuration with checkpoints every 100 steps.
2. Select candidates using the separate 1,000-record development pilot, not the frozen human-reviewed suite.
3. Compare extraction behavior on the new held-out FactScore and RAGTruth summary slices while checking that the other three tasks do not materially regress.
4. Lock one checkpoint and prompt before evaluating the frozen human-reviewed suite again. Record that as a new model evaluation, without changing or training on the frozen gold cases.

Success means a material extraction improvement on the non-frozen development data, preserved no-claim behavior, and no material regression in search planning, evidence fidelity, or verdict accuracy. The exact frozen-suite score may remain capped by inconsistent accepted gold boundaries, so qualitative error review remains necessary.

## Run results

Tinker session `38046c2f-c6c1-53f9-88b9-b0d3692c46ae` completed 625 steps and processed 4,304,110 training tokens. Step 200 had the lowest periodic development NLL at 0.06554. Step 500 was close at 0.06610. The step-200 sampler is `tinker://38046c2f-c6c1-53f9-88b9-b0d3692c46ae:train:0/sampler_weights/000200`.

| Evaluation | Previous step 400 | Candidate step 200 |
| --- | ---: | ---: |
| Development extraction F1, revised prompt | 0.5806 | 0.7941 |
| Development evidence source-ID F1 | 0.9630 | 0.8571 |
| Development verdict accuracy | 75.0% | 75.0% |
| Frozen extraction F1, original prompt | 0.2911 | 0.0000 |
| Frozen extraction schema validity, original prompt | 23/24 | 6/24 |
| Frozen extraction F1, revised-prompt diagnostic | — | 0.2614 |
| Frozen extraction schema validity, revised-prompt diagnostic | — | 23/24 |

The matched development comparison used 24 cases per task and excluded frozen IDs. Both checkpoints received the revised extraction prompt there. The biggest extraction gain came from the five FActScore biographies, where F1 increased from 0.4691 to 0.9067. Those development labels use the same sentence-splitting rule as the training labels. On the frozen suite, the original prompt elicited alternate field names for all 18 claim-bearing inputs. The revised prompt largely recovered schema validity, and all six no-claim inputs were handled correctly. Exact-text F1 still fell short of the previous checkpoint.

An overlap audit found zero exact task-and-input matches between the training pilot and frozen suite. The periodic 256-row development check used to select the candidate included 18 frozen IDs, two of them extraction cases, so the full frozen comparison is partly exposed to model selection. On the 22 extraction cases absent from those periodic checks, the previous checkpoint scored 0.2844 and the candidate with its revised prompt scored 0.2529. Future checkpoint selection should filter frozen IDs before taking the development sample.

The previously deployed checkpoint remains the runtime default. This repair improved extraction on the development sample, but failed to improve frozen extraction F1 and reduced evidence fidelity on development. The next data refinement should distinguish checkable assertions from opinions and instructions within long passages and annotate claim boundaries directly.

Run metrics and checkpoints are in `runs/qwen35-4b-extraction-repair-20261207/`. Predictions and summaries are in `runs/eval-extraction-repair-development-20261207/`, `runs/eval-extraction-repair-frozen-20261207/`, and `runs/eval-extraction-repair-frozen-prompt-diagnostic-20261207/`.
