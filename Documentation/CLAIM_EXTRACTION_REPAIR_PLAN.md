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
