"""Create deterministic, task- and source-balanced Tinker pilot datasets.

The complete converted corpus is intentionally much larger than a sensible
first training run. This script reservoir-samples within every source dataset,
then draws round-robin across sources for each task. It keeps the repository's
train and eval splits separate and writes ordinary conversation JSONL that
tinker-cookbook can consume directly.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from hashlib import sha256
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
PROCESSED = ROOT / "data" / "processed"
DEFAULT_OUT = ROOT / "data" / "tinker"
TASKS = (
    "claim_extraction",
    "search_planning",
    "evidence_selection",
    "claim_evaluation",
)


def source_key(row: dict) -> str:
    return row.get("source_dataset", "unknown")


def source_label_key(row: dict) -> str:
    """Stratum for claim evaluation: source plus gold verdict."""
    label = json.loads(row["messages"][-1]["content"]).get("label", "unknown")
    return f"{source_key(row)}|{label}"


def source_balanced_sample(
    path: Path, size: int, seed: str, *, key=source_key, exclude: frozenset[str] = frozenset(),
) -> tuple[list[dict], int]:
    """Sample a task without allowing its largest source to dominate.

    Each source gets an independent reservoir of at most ``size`` rows. The
    final sample cycles across those reservoirs until the requested size is
    reached. Small sources are therefore fully represented before large sources
    fill the remaining slots.
    """

    samples: dict[str, list[str]] = {}
    source_rngs: dict[str, random.Random] = {}
    source_seen: Counter = Counter()
    seen = 0
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("example_id") in exclude:
                continue
            source = key(row)
            if source not in source_rngs:
                source_rngs[source] = random.Random(f"{seed}:{source}")
            seen += 1
            source_seen[source] += 1
            sample = samples.setdefault(source, [])
            if len(sample) < size:
                sample.append(line)
                continue
            replacement = source_rngs[source].randrange(source_seen[source])
            if replacement < size:
                sample[replacement] = line

    source_order = sorted(samples)
    random.Random(f"{seed}:source-order").shuffle(source_order)
    for source in source_order:
        random.Random(f"{seed}:{source}:shuffle").shuffle(samples[source])

    selected: list[str] = []
    offsets = {source: 0 for source in source_order}
    active = list(source_order)
    while active and len(selected) < size:
        next_active = []
        for source in active:
            offset = offsets[source]
            if offset < len(samples[source]) and len(selected) < size:
                selected.append(samples[source][offset])
                offsets[source] += 1
            if offsets[source] < len(samples[source]):
                next_active.append(source)
        active = next_active

    rows = [json.loads(line) for line in selected]
    for row in rows:
        if row.get("task") != path.stem:
            raise ValueError(f"Task mismatch in {path}: {row.get('task')!r}")
        messages = row.get("messages")
        if not isinstance(messages, list) or len(messages) != 3:
            raise ValueError(f"Invalid messages in {path}: {row.get('example_id')!r}")
    return rows, seen


def mix_runtime_prompt(rows: list[dict], share: float) -> None:
    """Swap in the deployed runtime prompt for a stable share of rows.

    Training only on a revised prompt made the extraction-repair checkpoint
    emit the wrong schema under the runtime prompt. Mixing both prompts keeps
    the adapter usable whichever prompt the pipeline sends.
    """

    from background_checkers.model import SYSTEM_PROMPTS

    for row in rows:
        bucket = int(sha256(row["example_id"].encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF
        if bucket < share:
            row["messages"][0]["content"] = SYSTEM_PROMPTS["claim_extraction"]
            row.setdefault("tags", []).append("runtime_prompt")


def summarize(rows: list[dict]) -> dict:
    by_task = Counter(row["task"] for row in rows)
    by_source = Counter(row.get("source_dataset", "unknown") for row in rows)
    labels: Counter = Counter()
    for row in rows:
        if row["task"] == "claim_evaluation":
            output = json.loads(row["messages"][-1]["content"])
            labels[output["label"]] += 1
    return {
        "total": len(rows),
        "by_task": dict(sorted(by_task.items())),
        "by_source": dict(sorted(by_source.items())),
        "claim_evaluation_labels": dict(sorted(labels.items())),
    }


def write_jsonl(path: Path, rows: list[dict]) -> str:
    digest = sha256()
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            line = json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
            handle.write(line)
            digest.update(line.encode("utf-8"))
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-per-task", type=int, default=2500)
    parser.add_argument("--eval-per-task", type=int, default=250)
    parser.add_argument("--seed", type=int, default=5870)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument(
        "--exclude-ids", type=Path, action="append", default=[],
        help="JSONL whose example_id values are kept out of both pilot splits (e.g. the frozen suite).",
    )
    parser.add_argument(
        "--stratify-verdicts", action="store_true",
        help="Balance claim evaluation across source and gold label instead of source only.",
    )
    parser.add_argument(
        "--runtime-prompt-share", type=float, default=0.0,
        help="Share of claim-extraction rows whose system prompt is replaced by the runtime prompt.",
    )
    args = parser.parse_args()
    if not 0.0 <= args.runtime_prompt_share <= 1.0:
        parser.error("--runtime-prompt-share must be between 0 and 1")
    exclude = frozenset(
        json.loads(line)["example_id"]
        for path in args.exclude_ids
        for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    )

    if args.train_per_task < 1 or args.eval_per_task < 1:
        parser.error("sample sizes must be positive")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, dict] = {}
    source_sizes: dict[str, int] = {}

    for split, per_task in (("train", args.train_per_task), ("eval", args.eval_per_task)):
        rows: list[dict] = []
        for task in TASKS:
            path = PROCESSED / split / f"{task}.jsonl"
            key = source_label_key if (task == "claim_evaluation" and args.stratify_verdicts) else source_key
            selected, seen = source_balanced_sample(
                path, per_task, seed=f"{args.seed}:{split}:{task}", key=key, exclude=exclude,
            )
            if task == "claim_extraction" and args.runtime_prompt_share:
                mix_runtime_prompt(selected, args.runtime_prompt_share)
            rows.extend(selected)
            source_sizes[f"{split}/{task}"] = seen

        random.Random(f"{args.seed}:{split}:shuffle").shuffle(rows)
        output = args.out_dir / f"pilot_{split}.jsonl"
        digest = write_jsonl(output, rows)
        outputs[split] = {
            "path": str(output.resolve().relative_to(ROOT)),
            "sha256": digest,
            **summarize(rows),
        }

    manifest = {
        "seed": args.seed,
        "excluded_ids": len(exclude),
        "excluded_id_sources": [str(path) for path in args.exclude_ids],
        "stratify_verdicts": args.stratify_verdicts,
        "runtime_prompt_share": args.runtime_prompt_share,
        "sampling_strategy": "equal round-robin across source_dataset within each task" + (" (claim evaluation: source and label)" if args.stratify_verdicts else ""),
        "requested_per_task": {
            "train": args.train_per_task,
            "eval": args.eval_per_task,
        },
        "source_sizes": source_sizes,
        "outputs": outputs,
    }
    manifest_path = args.out_dir / "pilot_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
