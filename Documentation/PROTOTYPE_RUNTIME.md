# End-to-End Prototype Runtime

Last updated: 2026-12-07

The repository now contains a working command-line prototype of the complete Background Checkers pipeline:

```text
input text
  -> claim extraction
  -> search planning
  -> live web search
  -> bounded page retrieval and text extraction
  -> evidence selection
  -> deterministic evidence checks
  -> claim evaluation
  -> cited JSON report
```

The four model stages use the selected checkpoint, balanced-candidate step 200 (see `BALANCED_MODEL_PLAN.md`):

```text
tinker://af4f51e4-dc1c-5ba4-9291-9b82cf05a4cd:train:0/sampler_weights/000200
```

This is a controlled research prototype, not a production fact-checking service. Its output is a preliminary evidence-consistency check and always needs source inspection for consequential use.

## Main components

| Path | Responsibility |
| --- | --- |
| `scripts/run_prototype.py` | Guarded command-line entry point and JSON report writer. |
| `background_checkers/model.py` | Tinker sampler lifecycle, task prompts, output parsing, and one schema-correction retry. |
| `background_checkers/schemas.py` | Exact runtime validation for all four task outputs. |
| `background_checkers/search.py` | DDGS and Brave search providers, URL normalization, and result deduplication. |
| `background_checkers/retrieval.py` | Bounded concurrent retrieval, public-address checks, HTML text extraction, and relevant excerpts. |
| `background_checkers/pipeline.py` | Claim-by-claim orchestration, refinement limits, evidence contracts, citations, and audit report. |
| `tests/test_prototype.py` | Offline tests for schemas, fallbacks, source integrity, and the complete orchestration path. |

## Install and authenticate

The existing project environment already contains Tinker. To recreate the prototype dependencies:

```powershell
uv pip install --python .venv\Scripts\python.exe -r requirements-prototype.txt
```

Authenticate without putting a Tinker key in the repository:

```powershell
.\.venv\Scripts\tinker.exe auth login
.\.venv\Scripts\tinker.exe auth status
```

The default search provider is DDGS and needs no key. It is convenient for a demo but can fail transiently. For a more stable provider, obtain a Brave Search API key and set it only in the current shell:

```powershell
$env:BRAVE_SEARCH_API_KEY = "your-key"
```

The `.env.example` file documents the variable name. The runtime does not automatically load `.env`, and `.env` is gitignored.

## Run the prototype

First print the plan without making paid Tinker or live search calls:

```powershell
.\.venv\Scripts\python.exe scripts\run_prototype.py `
  --text "The Eiffel Tower was completed in 1889."
```

Then explicitly allow execution:

```powershell
.\.venv\Scripts\python.exe scripts\run_prototype.py `
  --execute `
  --text "The Eiffel Tower was completed in 1889."
```

Use Brave when configured:

```powershell
.\.venv\Scripts\python.exe scripts\run_prototype.py `
  --execute --provider brave `
  --file .\input.txt `
  --output .\prototype_outputs\input-report.json
```

The default output location is `prototype_outputs/report-<timestamp>.json`. That directory is ignored because reports can contain the submitted text, retrieved excerpts, and service identifiers.

Useful limits include `--max-claims`, `--search-results`, `--max-refinements`, `--max-evidence`, `--fetch-concurrency`, `--fetch-timeout`, and `--max-page-bytes`. `--no-fetch` provides a lower-confidence snippet-only mode. The defaults bound model calls, network work, page size, and concurrency so one input cannot fan out without limit.

## Runtime integrity rules

The application does not trust model-generated citations directly. It:

- rejects model-selected source IDs that were not retrieved;
- restores titles, URLs, and excerpts from the retrieval record instead of accepting rewritten model fields;
- keeps at most one item per source domain and at most three evidence items by default;
- prefers successfully fetched page text over unverified search snippets;
- validates redirects and rejects private, loopback, link-local, and otherwise non-public destinations;
- makes only one search refinement by default and records every attempt;
- isolates a failed claim so other claims can still complete; and
- forces `Insufficient Evidence` when no usable evidence remains.

The JSON report preserves search queries, retrieval status, model decisions, dropped evidence counts, errors, verdicts, and citations for review.

## Verification performed

Run all offline checks with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The first live end-to-end smoke test processed “The Eiffel Tower was completed in 1889,” searched the web, retrieved usable Wikipedia and Britannica page text, and returned a supported verdict with citations. An official site blocked retrieval and fell back to its search snippet; the runtime was subsequently tightened so fetched page evidence is preferred and that fallback is not selected when fetched evidence exists.

## Known limitations and next steps

- HTML extraction is deliberately lightweight; PDFs, JavaScript-only pages, paywalls, and complex layouts need specialized handling.
- Prompt-injection text inside retrieved pages is not yet classified or stripped beyond treating page content as data in the prompts.
- A formal robots/publisher-policy layer and cache/archive policy are not implemented.
- Domain uniqueness is only a practical approximation of editorial independence; syndicated or commonly owned sources can still appear independent.
- DDGS is an unofficial convenience provider. Brave requires a separate account, key, and its own usage/cost review.
- The interface is a guarded CLI and JSON report, not yet a local web UI or browser extension.
- The selected checkpoint has now been measured once on a frozen, human-reviewed 96-example suite. Search planning and evidence fidelity are strong on that suite, but claim boundaries remain weak and all six verdict errors involved `Insufficient Evidence`; consequential outputs still require source inspection. See `FINAL_PROTOTYPE_EVALUATION.md`.

The next application layer can wrap `PrototypePipeline` in a small local API/UI without changing the task schemas or report format.

## Local web UI

`scripts/run_ui.py` serves the same pipeline as a local web page. Its `--execute` flag works like the CLI's: without it, use `--demo`, which makes no paid calls. See [LOCAL_UI.md](LOCAL_UI.md).

## End-to-end evaluation

`scripts/evaluate_pipeline.py` sends nine synthetic passages through the runtime using a shared searchable corpus. It compares the current pipeline, a stricter extraction prompt with the same checkpoint, and an extraction-only adapter paired with the current downstream checkpoint. The same corpus and retrieval limits apply to all variants. Run the command below in plan mode first. Add `--execute` to allow paid Tinker inference. Use a new output directory for each run.

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_pipeline.py --output prototype_outputs\pipeline-eval-v1
```

The primary score divides claims with the expected verdict and at least one preapproved citation URL by all gold claims, including those the extractor missed. Per-case reports include missed claims, unmatched and duplicate outputs, wrong labels, missing citations, and processing errors. Matching uses normalized text and prespecified aliases. An unmatched output may be a valid paraphrase that needs manual review. The benchmark tests the full model pipeline against controlled evidence. Its synthetic corpus and small sample limit what it can establish about live web retrieval or real passages.

| Configuration | Gold claims matched | Unmatched outputs | Correct cited verdicts |
| --- | ---: | ---: | ---: |
| Current step 400 throughout | 14/14 | 4 | 12/14 |
| Step 400 with stricter extraction prompt | 12/14 | 3 | 10/14 |
| Step 200 for extraction, step 400 downstream | 14/14 | 3 | 12/14 |

All configurations passed both no-claim cases. The stricter prompt omitted a pronoun-linked claim and attached a list marker to another claim, causing an exact-match miss despite the correct verdict and citation. Every configuration cited a bus report for a tram-ridership verdict and treated evidence from the wrong half of a survey area as a contradiction. The extraction-only adapter reduced unmatched outputs by one overall and tied the baseline for correct cited verdicts. The runtime default remains step 400. The [fixture](../tests/fixtures/pipeline_eval.json), [machine-readable summary](../prototype_outputs/pipeline-eval-v1/summary.json), and three per-passage reports under `prototype_outputs/pipeline-eval-v1/` are versioned because this run uses only synthetic inputs and sources.

### Benchmark v2

The v1 headline counted only correctly cited gold claims, so a model that extracted every sentence, including commands and opinions, tied the best checkpoint. `scripts/evaluate_pipeline.py` now defaults to `tests/fixtures/pipeline_eval_v2.json`. It has 18 passages and 38 gold claims, with decoy documents, compound and long mixed passages, and nine Insufficient Evidence claims. The headline is `end_to_end_f1`, whose precision term counts every emitted claim. v1 results above remain reproducible with `--suite testsixtures\pipeline_eval.json`. Details and rescored v1 results are in [BALANCED_MODEL_PLAN.md](BALANCED_MODEL_PLAN.md).

The 2026-12-07 v2 run covered all 25 available models. Balanced-candidate step 200 scored highest, with 0.62 end-to-end F1 and 24 of 38 claims resolved, and became the runtime default. The previous step-400 default scored 0.51 (20/38). No model resolves more than 4 of the 9 Insufficient Evidence claims.

### All-checkpoint comparison

The 2026-12-07 run evaluated 18 available model variants on five configurations. These were the 96-case original benchmark, 96-case matched development benchmark, 96-case frozen human review suite, 24-case extraction prompt diagnostic, and nine-passage synthetic end-to-end benchmark. Each model ran all four stages in the end-to-end comparison. The standalone task runs used temperature 0 and a 1,024-token generation cap. The pipeline used its normal schema correction retry, fixed-corpus search, and no live page fetching.

- [Comparison CSV](../runs/eval-all-models-20261207/comparison.csv) contains every model-suite combination and its status.
- [Manifest](../runs/eval-all-models-20261207/manifest.json) records checkpoint paths, suite sizes, and hashes.
- [Task summary](../runs/eval-all-models-20261207/task-summary.json), [pipeline summary](../runs/eval-all-models-20261207/pipeline-summary.json), and [archived summary](../runs/eval-all-models-20261207/archived-summary.json) preserve aggregate metrics. Per-model files in the same directory preserve predictions and scored cases.

The matrix contains 90 fresh results, two full-suite archival results, one archival subset, and 27 unavailable combinations. The archived human-reviewed result covers 73 of 96 cases and has different per-task denominators. Four of the 18 freshly evaluated variants tied at 12 of 14 correctly cited verdicts on the small synthetic benchmark. Human-review repair step 300 matched the current step 400 end to end and improved frozen extraction F1 from 0.2911 to 0.3303. It correctly returned an empty claim list on five of six frozen no-claim cases. Step 400 did so on all six and remains the runtime default.

To reproduce the matrix, run the command below in plan mode. Add `--execute` for paid sampling against the checkpoints currently available in Tinker. Use a fresh output path. Run with `--report-only` and the recorded output path to regenerate the CSV from saved results.

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_all_models.py --concurrency 48 --output runs\eval-all-models-new
```
