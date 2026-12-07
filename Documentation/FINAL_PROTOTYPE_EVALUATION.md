# Final Prototype Evaluation

Date: 2026-12-07

## Evaluation contract

The final suite contains 96 human-reviewed examples, 24 per task. Reviewer notes were applied to 38 flagged gold outputs; 58 accepted outputs were preserved. The suite was frozen before the selected checkpoint was evaluated.

- Frozen suite: `runs/human-review/frozen_suite_v1.jsonl`
- Frozen suite SHA-256: `faae154a7fb8c39abaa6734cb34e8de298f98cb497862b490b06d03767f8e9bb`
- Tinker-format SHA-256: `cedd846874bc6dc168316b97b5c586dd6f1ac8afb7f34cc8db357aa077aff389`
- Exact frozen user/gold overlap with the training pilot: `0`
- Example-ID overlap with the training pilot: `0`

## Training and checkpoint selection

The human-review-guided repair run used `Qwen/Qwen3.5-4B`, LoRA rank 16, batch size 16, a linear `1e-4` learning-rate schedule, and 625 steps over 4,174,717 tokens. The run completed successfully in Tinker session `fc30f84f-8c0f-5eaa-9929-0c466f9eff93`.

Checkpoint selection used only the separate 1,000-record pilot evaluation split:

| Step | Held-out NLL | Held-out BPB |
| ---: | ---: | ---: |
| 0 | 1.08893 | 0.20334 |
| 100 | 0.08756 | 0.02126 |
| 200 | 0.07602 | 0.01981 |
| 300 | 0.06917 | 0.01917 |
| **400** | **0.06355** | 0.01833 |
| 500 | 0.07371 | 0.01855 |
| 600 | 0.07369 | **0.01827** |

Step 400 was selected by the run's established held-out-NLL criterion. The frozen human-reviewed suite was not used for checkpoint selection.

Selected sampler:

```text
tinker://fc30f84f-8c0f-5eaa-9929-0c466f9eff93:train:0/sampler_weights/000400
```

## Frozen-suite results

| Task | Primary metric | Result | Other important results |
| --- | --- | ---: | --- |
| Claim extraction | Exact-text claim micro-F1 | 0.2911 | 95.8% strict schema; 100% no-claim accuracy |
| Search planning | Mean query-token F1 | 0.8685 | 100% strict schema; 100% target/all-claim number preservation |
| Evidence selection | Source-ID micro-F1 | 0.9655 | 100% exact copying; 64.3% stance; 92.9% quality; 66.7% refinement |
| Claim evaluation | Label accuracy | 75.0% | macro-F1 0.7488; source-ID F1 1.000 |

Complete predictions and machine-readable metrics are under `runs/eval-human-reviewed-v1-step400-20261207/`.

## Matched comparison with the previous selected checkpoint

The previous step-200 weights expired before this final evaluation. Archived predictions overlap 73 frozen examples, allowing a limited apples-to-apples comparison. The missing 23 examples are mostly extraction and search cases, so the full 96-case metrics above remain the primary result.

| Metric on 73 shared examples | Previous step 200 | New step 400 |
| --- | ---: | ---: |
| Claim extraction micro-F1 (9 examples) | 0.2430 | 0.1618 |
| Search query-token F1 (16 examples) | 0.4352 | **0.8828** |
| Search target-number preservation | 68.8% | **100%** |
| Search all-claim-number preservation | 56.3% | **100%** |
| Evidence source-ID F1 | 0.9655 | 0.9655 |
| Evidence quality accuracy | 85.7% | **92.9%** |
| Evidence refinement accuracy | 58.3% | **66.7%** |
| Verdict accuracy | 75.0% | 75.0% |

The repair decisively improved search planning and modestly improved evidence metadata/refinement. It did not improve verdict accuracy, and exact-text extraction performance declined on the small nine-example shared subset.

## Failure analysis

### Claim extraction

Claim extraction remains the main blocker to stronger end-to-end quality. Failures include severe over-splitting, omitted claims, paraphrases that fail exact-text matching, and one invalid output. The frozen suite also preserves the reviewers' accepted treatment of some instructional text, while the system prompt says to exclude commands and instructions; this makes a few exact-target comparisons internally difficult. Future work should add a separate, exhaustively annotated extraction training set rather than reuse these evaluation cases.

### Search planning

The claim-preserving repair achieved its intended result. All numbers were preserved. Four queries differed from the gold wording, usually because the model searched the asserted answer rather than restating the original question. These were still structurally valid but received low token-overlap scores.

### Evidence selection

The model almost always selected the correct source IDs and copied fields exactly. Remaining errors concern semantics: it overstates `supports`/`contradicts` when evidence is merely contextual and often fails to request refinement for partial evidence.

### Claim evaluation

Every wrong verdict involved an `Insufficient Evidence` gold label. Three were predicted `Supported` and three `Contradicted`. Clear support and direct contradiction had 100% recall in this suite, but partial, scope-mismatched, or under-specified excerpts still trigger overconfident verdicts.

## Conclusion

The repository now contains a complete, measurable fact-checking prototype with a frozen human-reviewed evaluation. The data repair substantially improved search-query fidelity and preserved evidence integrity. Further paid training is not justified without new non-evaluation training data focused on exhaustive claim boundaries and conservative handling of partial evidence.
