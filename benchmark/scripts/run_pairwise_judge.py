#!/usr/bin/env python3
"""Blind and judge all matched condition pairs in both presentation orders."""

from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

from comparison_common import (
    COMPARISON_ROOT,
    collect_submission,
    final_text,
    parse_result_json,
    read_jsonl,
    stable_int,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", default="medium", choices=("low", "medium", "high", "xhigh", "max"))
    parser.add_argument("--passes", type=int, default=2, help="Two passes reverse A/B order.")
    parser.add_argument("--max-budget-usd", type=float, default=0.5, help="Maximum per pair judgment.")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def load_task(task_id: str) -> dict[str, Any]:
    tasks_path = COMPARISON_ROOT.parent / "tasks" / "tasks.jsonl"
    for line in tasks_path.read_text(encoding="utf-8").splitlines():
        task = json.loads(line)
        if task["id"] == task_id:
            return task
    raise KeyError(task_id)


def build_prompt(task: dict[str, Any], submission_a: str, submission_b: str) -> str:
    rubric = (COMPARISON_ROOT / "judge-rubric.md").read_text(encoding="utf-8")
    return f"""{rubric}

# Task

Data description:
{task.get('data_description', '')}

Research task:
{task['problem']}

Required format:
{task.get('scoring', {}).get('format') or task.get('expected_output', '')}

# Submission A

{submission_a}

# Submission B

{submission_b}
"""


def main() -> None:
    args = parse_args()
    run_dir = args.run_dir.resolve()
    metadata = json.loads((run_dir / "metadata.json").read_text(encoding="utf-8"))
    judge_dir = run_dir / "judge"
    judge_dir.mkdir(parents=True, exist_ok=True)
    judge_schema = (COMPARISON_ROOT / "judge-schema.json").read_text(encoding="utf-8")
    judge_metadata = {
        "model": args.model,
        "effort": args.effort,
        "passes": args.passes,
        "max_budget_usd_per_judgment": args.max_budget_usd,
        "claude_version": subprocess.check_output(["claude", "--version"], text=True).strip(),
    }
    (run_dir / "judge_metadata.json").write_text(
        json.dumps(judge_metadata, indent=2) + "\n", encoding="utf-8"
    )
    records_path = run_dir / "judge_records.jsonl"
    existing_ids = set()
    if records_path.exists() and not args.force:
        existing_ids = {row.get("judgment_id") for row in read_jsonl(records_path) if row.get("valid")}

    conditions = list(metadata["conditions"])
    for task_id in metadata["task_ids"]:
        task = load_task(task_id)
        for repetition in range(1, int(metadata["repeats"]) + 1):
            cell = f"{task_id}__r{repetition:02d}"
            submissions = {}
            for condition in conditions:
                trace = run_dir / "traces" / condition / f"{cell}.jsonl"
                workspace = run_dir / "workspaces" / condition / cell
                if trace.exists():
                    submissions[condition] = collect_submission(workspace, trace)
            for left, right in itertools.combinations(sorted(submissions), 2):
                for pass_index in range(1, args.passes + 1):
                    judgment_id = f"{cell}__{left}__{right}__p{pass_index:02d}"
                    if judgment_id in existing_ids:
                        continue
                    reverse = pass_index % 2 == 0
                    if args.passes == 1:
                        reverse = bool(stable_int(judgment_id) % 2)
                    condition_a, condition_b = (right, left) if reverse else (left, right)
                    prompt = build_prompt(task, submissions[condition_a], submissions[condition_b])
                    trace_path = judge_dir / f"{judgment_id}.jsonl"
                    stderr_path = judge_dir / f"{judgment_id}.stderr.txt"
                    command = [
                        "claude",
                        "-p",
                        "--output-format",
                        "stream-json",
                        "--verbose",
                        "--no-session-persistence",
                        "--disable-slash-commands",
                        "--model",
                        args.model,
                        "--effort",
                        args.effort,
                        "--max-budget-usd",
                        str(args.max_budget_usd),
                        "--tools",
                        "",
                        "--json-schema",
                        judge_schema,
                    ]
                    started = time.monotonic()
                    with trace_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
                        completed = subprocess.run(
                            command,
                            input=prompt,
                            text=True,
                            stdout=stdout,
                            stderr=stderr,
                            cwd=run_dir,
                            env={**os.environ, "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"},
                        )
                    events = read_jsonl(trace_path)
                    raw_result = final_text(events)
                    decision = parse_result_json(raw_result)
                    record = {
                        "judgment_id": judgment_id,
                        "task": task_id,
                        "repetition": repetition,
                        "pass": pass_index,
                        "condition_a": condition_a,
                        "condition_b": condition_b,
                        "judge_model": args.model,
                        "seconds": round(time.monotonic() - started, 3),
                        "exit_code": completed.returncode,
                        "valid": decision is not None,
                        "decision": decision,
                        "trace": str(trace_path.relative_to(run_dir)),
                    }
                    with records_path.open("a", encoding="utf-8") as records:
                        records.write(json.dumps(record, ensure_ascii=False) + "\n")
                    print(f"[{task_id} r{repetition:02d} p{pass_index}] {condition_a} vs {condition_b}")
                    if not record["valid"]:
                        print(f"  invalid judgment; inspect {stderr_path}")
    print(records_path)


if __name__ == "__main__":
    main()
