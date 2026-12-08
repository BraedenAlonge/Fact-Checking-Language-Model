"""Evaluate each project checkpoint on the same recovered benchmark inputs."""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tinker
from tinker_cookbook import renderers
from tinker_cookbook.tokenizer_utils import get_tokenizer

from background_checkers.model import ModelResponseError, TinkerTaskModel
from background_checkers.pipeline import PipelineConfig, PrototypePipeline
from background_checkers.retrieval import PageRetriever
from scripts.evaluate_pipeline import CorpusSearch, SPAN_PROMPT, score_case
from scripts.evaluate_pipeline import summarize as summarize_pipeline
from scripts.evaluate_tinker_checkpoint import (
    build_suite, load_rows, sample_one, score_row, summarize,
)

BASE = "Qwen/Qwen3.5-4B"
RENDERER = "qwen3_5_disable_thinking"
RUNS = {
    "smoke": "qwen35-4b-smoke-20261109-011558",
    "first_pilot": "qwen35-4b-pilot-20261109-0125",
    "first_repair": "qwen35-4b-repaired-pilot-20261109-125133",
    "human_review_repair": "qwen35-4b-smoke-20261206-232043",
    "extraction_repair": "qwen35-4b-extraction-repair-20261207",
    "balanced_candidate": "qwen35-4b-balanced-candidate-20261207",
}


def checkpoints() -> dict[str, str | None]:
    result = {"base": None}
    for label, directory in RUNS.items():
        path = ROOT / "runs" / directory / "checkpoints.jsonl"
        if not path.exists():
            continue
        for row in load_rows(path):
            result[f"{label}_{row['name']}"] = row["sampler_path"]
    return result


def task_suites() -> dict[str, list[dict]]:
    runs = ROOT / "runs"
    past = subprocess.check_output(
        ["git", "show", "56e5d59:data/tinker/pilot_eval.jsonl"], cwd=ROOT,
    )
    old_rows = {row["example_id"]: row for row in map(json.loads, past.splitlines())}
    old_predictions = load_rows(runs / "eval-repaired-suite-baseline-20261109/predictions.jsonl")
    original = []
    for prediction in old_predictions:
        if prediction["model"] != "base":
            continue
        row = old_rows[prediction["example_id"]]
        if json.loads(row["messages"][2]["content"]) != json.loads(prediction["expected"]):
            raise ValueError(f"Historical gold mismatch in {row['example_id']}")
        original.append(row)
    if len(original) != 96 or len({row["example_id"] for row in original}) != 96:
        raise ValueError("Expected 96 distinct original evaluation cases")
    frozen = load_rows(runs / "human-review/frozen_tinker_eval_v1.jsonl")
    frozen_ids = {row["example_id"] for row in frozen}
    dev = [
        row for row in load_rows(ROOT / "data/tinker/pilot_eval.jsonl")
        if row["example_id"] not in frozen_ids
    ]
    diagnostic = [
        {**row, "messages": [{"role": "system", "content": SPAN_PROMPT}, *row["messages"][1:]]}
        for row in frozen if row["task"] == "claim_extraction"
    ]
    return {
        "human_frozen": frozen, "matched_development": build_suite(dev, 24, 5870),
        "historical_benchmark": original, "human_span_prompt": diagnostic,
    }


def save(path: Path, value: dict | list) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def archive_results(output: Path, suites: dict[str, list[dict]]) -> None:
    archive_files = (
        ("historical_benchmark", "eval-repaired-pilot-20261109", "repaired_step200", "first_repair_000200"),
        ("historical_benchmark", "eval-repaired-step500-20261109", "repaired_step500", "first_repair_000500"),
        ("human_frozen", "eval-human-reviewed-v1-matched-comparison-20261207", "previous_repaired_step200", "first_repair_000200"),
    )
    results = {}
    for suite, directory, archived_label, model in archive_files:
        by_id = {row["example_id"]: row for row in suites[suite]}
        path = ROOT / "runs" / directory / "predictions.jsonl"
        predictions = []
        rows = []
        for record in load_rows(path):
            if record["model"] != archived_label:
                continue
            row = by_id[record["example_id"]]
            if json.loads(record["expected"]) != json.loads(row["messages"][2]["content"]):
                raise ValueError(f"Archived gold mismatch for {record['example_id']}")
            rows.append(row)
            predictions.append({
                **record, "model": model, "scores": score_row(row, record["prediction"]),
            })
        if not rows or len({row["example_id"] for row in rows}) != len(rows):
            raise ValueError(f"Missing or duplicate archive inputs in {path}")
        results.setdefault(suite, {})[model] = {
            "status": "archived_full" if len(rows) == len(by_id) else "archived_subset",
            "source": str(path.relative_to(ROOT)),
            "expected_cases": len(by_id),
            "scored_cases": len(rows),
            "metrics": summarize(predictions, rows)["models"][model],
        }
    save(output / "archived-summary.json", results)


def write_matrix(output: Path) -> None:
    manifest = json.loads((output / "manifest.json").read_bytes())
    summaries = [output / f"{name}.json" for name in (
        "task-summary", "pipeline-summary", "archived-summary",
    )]
    task, pipeline, archived = [
        json.loads(path.read_bytes()) if path.exists() else {} for path in summaries
    ]
    fields = (
        "model", "suite", "status", "cases", "extraction_f1", "no_claim_accuracy",
        "search_f1", "evidence_f1", "verdict_accuracy", "pipeline_gold_claims",
        "pipeline_matched_claims", "pipeline_unmatched_outputs", "pipeline_correct_cited",
        "pipeline_correct_cited_rate", "pipeline_f1", "pipeline_precision",
        "pipeline_non_claim_outputs", "sampling_errors",
    )
    with (output / "comparison.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for model in [*manifest["available"], *manifest["not_listed"]]:
            for suite in [*manifest["task_suites"], "end_to_end"]:
                result = (pipeline.get(model, {}) if suite == "end_to_end"
                          else task.get(suite, {}).get(model, {}))
                archive = archived.get(suite, {}).get(model, {})
                if result.get("error") or (not result and task.get(model, {}).get("error")):
                    status = "failed"
                elif result:
                    status = "fresh_with_sampling_errors" if result.get("sampling_errors") else "fresh"
                elif archive:
                    status, result = archive["status"], archive
                else:
                    status = "unavailable" if model in manifest["not_listed"] else "pending"
                metrics = result.get("metrics", {})
                extraction = metrics.get("claim_extraction", {})
                counts = result.get("counts", {})
                writer.writerow({
                    "model": model, "suite": suite, "status": status,
                    "cases": result.get("passages", result.get(
                        "scored_cases", sum(row["records"] for row in metrics.values())
                    )) or None,
                    "extraction_f1": extraction.get("claim_micro_f1"),
                    "no_claim_accuracy": extraction.get("no_claim_accuracy", result.get("no_claim_accuracy")),
                    "search_f1": metrics.get("search_planning", {}).get("mean_query_token_f1"),
                    "evidence_f1": metrics.get("evidence_selection", {}).get("evidence_micro_f1"),
                    "verdict_accuracy": metrics.get("claim_evaluation", {}).get("label_accuracy"),
                    "pipeline_gold_claims": counts.get("gold_claims"),
                    "pipeline_matched_claims": counts.get("matched_claims"),
                    "pipeline_unmatched_outputs": counts.get("unmatched_output", 0) if counts else None,
                    "pipeline_correct_cited": counts.get("correct_cited", 0) if counts else None,
                    "pipeline_correct_cited_rate": result.get("correct_cited_verdict_rate"),
                    "pipeline_f1": result.get("end_to_end_f1"),
                    "pipeline_precision": result.get("end_to_end_precision"),
                    "pipeline_non_claim_outputs": result.get("non_claim_outputs"),
                    "sampling_errors": result.get("sampling_errors"),
                })


async def task_results(args, models, suites, semaphore, status) -> None:
    tokenizer = get_tokenizer(BASE)
    renderer = renderers.get_renderer(RENDERER, tokenizer, model_name=BASE)
    with tinker.ServiceClient(display_name="fact-checker-matched-task-evaluation") as service:
        clients = {}
        for model, checkpoint in models.items():
            try:
                clients[model] = await (
                    service.create_sampling_client(model_path=checkpoint) if checkpoint else
                    service.create_sampling_client(base_model=BASE)
                )
            except tinker.APIStatusError as exc:
                status[model] = {"error": f"Sampler initialization failed: {exc.status_code}"}
        save(args.output / "task-summary.json", status)

        async def evaluate(model, row):
            error = None
            try:
                async with semaphore:
                    prediction = await sample_one(clients[model], renderer, row["messages"], 1024)
            except (tinker.TinkerError, ValueError, KeyError, IndexError) as exc:
                prediction, error = "", f"{type(exc).__name__}: {exc}"
            return {
                "model": model, "task": row["task"], "example_id": row["example_id"],
                "prediction": prediction, "error": error, "scores": score_row(row, prediction),
            }

        for suite_name, rows in suites.items():
            async def model_suite(model):
                predictions = await asyncio.gather(*(evaluate(model, row) for row in rows))
                errors = sum(item["error"] is not None for item in predictions)
                task_scores = summarize(predictions, rows)["models"][model]
                save(args.output / f"{suite_name}-{model}.json", {
                    "sampling_errors": errors, "metrics": task_scores, "predictions": predictions,
                })
                return model, {"sampling_errors": errors, "metrics": task_scores}

            for job in asyncio.as_completed([model_suite(model) for model in clients]):
                model, summary = await job
                status.setdefault(suite_name, {})[model] = summary
                save(args.output / "task-summary.json", status)
                print(f"{suite_name}: {model} complete ({summary['sampling_errors']} sampling errors)", flush=True)


async def list_samplers() -> set[str]:
    with tinker.ServiceClient(display_name="fact-checker-model-inventory") as service:
        rest = service.create_rest_client()
        offset = 0
        available = set()
        while True:
            page = await rest.list_user_checkpoints(limit=100, offset=offset)
            available.update(cp.tinker_path for cp in page.checkpoints if cp.checkpoint_type == "sampler")
            offset += len(page.checkpoints)
            if not page.cursor or not page.checkpoints or offset >= page.cursor.total_count:
                return available


class LimitedTaskModel(TinkerTaskModel):
    def __init__(self, checkpoint, semaphore):
        super().__init__(checkpoint)
        self.semaphore = semaphore

    async def _generate(self, task, user_content, validator):
        async with self.semaphore:
            return await super()._generate(task, user_content, validator)


async def pipeline_results(args, models, fixture, semaphore, status) -> None:
    search = CorpusSearch(fixture["documents"])

    async def evaluate(model, checkpoint):
        config = PipelineConfig(
            checkpoint=checkpoint or BASE, fetch_pages=False, search_results_per_attempt=4,
        )
        async with LimitedTaskModel(checkpoint, semaphore) as client:
            pipeline = PrototypePipeline(client, search, PageRetriever(), config)

            async def case_result(case):
                report, error = None, None
                try:
                    report = await pipeline.run(case["text"])
                except ModelResponseError as exc:
                    error = str(exc)
                return {
                    "id": case["id"], "extraction_error": error, "report": report,
                    "score": score_case(case, report),
                }

            rows = await asyncio.gather(*(case_result(case) for case in fixture["cases"]))
        stats = summarize_pipeline(rows)
        save(args.output / f"pipeline-{model}.json", {"summary": stats, "records": rows})
        status[model] = stats
        print(f"Pipeline complete: {model}", flush=True)

    for start in range(0, len(models), 4):
        batch = list(models.items())[start:start + 4]
        outcomes = await asyncio.gather(*(evaluate(*item) for item in batch), return_exceptions=True)
        for (model, _), outcome in zip(batch, outcomes):
            if isinstance(outcome, Exception):
                status[model] = {"error": f"{type(outcome).__name__}: {outcome}"}
                print(f"Pipeline failed: {model}", flush=True)
        save(args.output / "pipeline-summary.json", status)


async def execute(args, all_models, suites, fixture) -> None:
    available = await list_samplers()
    models = {name: cp for name, cp in all_models.items() if not cp or cp in available}
    missing = {name: cp for name, cp in all_models.items() if cp and cp not in available}
    args.output.mkdir(parents=True, exist_ok=False)
    save(args.output / "manifest.json", {
        "available": models, "not_listed": missing, "base": BASE, "renderer": RENDERER,
        "task_max_tokens": 1024, "task_temperature": 0.0,
        "task_suites": {
            key: {"records": len(rows), "sha256": hashlib.sha256(
                json.dumps(rows, ensure_ascii=False, sort_keys=True).encode("utf-8")
            ).hexdigest()} for key, rows in suites.items()
        },
        "pipeline_fixture_sha256": hashlib.sha256(
            json.dumps(fixture, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest(),
    })
    print(f"{len(models)} available variants and {len(missing)} absent checkpoints", flush=True)
    archive_results(args.output, suites)
    semaphore = asyncio.Semaphore(args.concurrency)
    task_models = {
        name: cp for name, cp in models.items()
        if not args.task_models or any(name.startswith(prefix) for prefix in args.task_models)
    }
    await asyncio.gather(
        task_results(args, task_models, suites, semaphore, {}),
        pipeline_results(args, models, fixture, semaphore, {}),
    )
    write_matrix(args.output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--execute", action="store_true")
    mode.add_argument("--archive-only", action="store_true")
    mode.add_argument("--report-only", action="store_true")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--concurrency", type=int, default=32)
    parser.add_argument(
        "--pipeline-fixture", type=Path, default=ROOT / "tests/fixtures/pipeline_eval_v2.json",
        help="End-to-end fixture. v1 (pipeline_eval.json) reproduces the 2026-12-07 run.",
    )
    parser.add_argument(
        "--task-models", type=lambda v: [x for x in v.split(",") if x], default=[],
        help="Comma-separated model-name prefixes for the task suites (default: all). "
             "The end-to-end benchmark always runs for every model.",
    )
    args = parser.parse_args()
    if args.concurrency < 1:
        parser.error("--concurrency must be positive")
    if args.report_only:
        write_matrix(args.output)
        return
    models = checkpoints()
    suites = task_suites()
    fixture = json.loads(args.pipeline_fixture.read_bytes())
    print(json.dumps({
        "execute": args.execute, "models": list(models),
        "task_suite_models": [m for m in models if not args.task_models
                              or any(m.startswith(p) for p in args.task_models)],
        "task_suites": {name: len(rows) for name, rows in suites.items()},
        "pipeline_passages": len(fixture["cases"]),
    }, indent=2), flush=True)
    if args.execute:
        asyncio.run(execute(args, models, suites, fixture))
    elif args.archive_only:
        args.output.mkdir(parents=True, exist_ok=True)
        archive_results(args.output, suites)


if __name__ == "__main__":
    main()
