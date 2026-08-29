#!/usr/bin/env python3
"""Run matched baseline/current/legacy skill capability comparisons."""

from __future__ import annotations

import argparse
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.9
    import tomli as tomllib

from comparison_common import BENCHMARK_ROOT, COMPARISON_ROOT, REPO_ROOT, read_jsonl


DEFAULT_CONDITIONS = ("baseline", "pingouin_analyst", "legacy_plugin")
LEGACY_COMMIT = "fad1b71"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Exact Codex model used for every condition.")
    parser.add_argument("--effort", default="medium", choices=("low", "medium", "high", "xhigh", "max"))
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--task-id", action="append", default=[])
    parser.add_argument("--conditions", default=",".join(DEFAULT_CONDITIONS))
    parser.add_argument("--run-id", default="", help="Resume or name a run; default is a UTC timestamp.")
    parser.add_argument("--seed", type=int, default=20260829)
    parser.add_argument("--timeout-seconds", type=int, default=900, help="Wall-clock timeout per agent run.")
    parser.add_argument("--legacy-commit", default=LEGACY_COMMIT)
    parser.add_argument("--competitor-plugin", type=Path)
    parser.add_argument("--competitor-command", default="")
    parser.add_argument("--force", action="store_true", help="Rerun cells with an existing successful result event.")
    return parser.parse_args()


def load_tasks(selected_ids: list[str], limit: int) -> list[dict[str, Any]]:
    tasks_path = BENCHMARK_ROOT / "tasks" / "tasks.jsonl"
    tasks = [json.loads(line) for line in tasks_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not selected_ids:
        suite = json.loads((COMPARISON_ROOT / "suite.json").read_text(encoding="utf-8"))
        selected_ids = suite["task_ids"]
    by_id = {task["id"]: task for task in tasks}
    missing = [task_id for task_id in selected_ids if task_id not in by_id]
    if missing:
        raise SystemExit(f"Unknown task IDs: {', '.join(missing)}")
    selected = [by_id[task_id] for task_id in selected_ids]
    if limit > 0:
        selected = selected[:limit]
    for task in selected:
        dataset = BENCHMARK_ROOT / task["dataset"]
        if not dataset.exists():
            raise SystemExit(f"Dataset is unavailable for {task['id']}: {dataset}")
    return selected


def export_legacy_plugin(commit: str, destination: Path) -> None:
    marker = destination / ".source-commit"
    if marker.exists() and marker.read_text(encoding="utf-8").strip() == commit:
        return
    shutil.rmtree(destination, ignore_errors=True)
    destination.mkdir(parents=True, exist_ok=True)
    archive = subprocess.run(
        ["git", "archive", "--format=tar", commit],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        destination_root = destination.resolve()
        for member in tar.getmembers():
            target = (destination / member.name).resolve()
            if destination_root not in target.parents and target != destination_root:
                raise RuntimeError(f"Unsafe path in git archive: {member.name}")
        tar.extractall(destination)
    marker.write_text(commit + "\n", encoding="utf-8")


def condition_spec(condition: str, args: argparse.Namespace, legacy_dir: Path) -> tuple[Path | None, str]:
    if condition == "baseline":
        return None, ""
    if condition == "pingouin_analyst":
        return REPO_ROOT / "skills", "Use $pingouin-analyst in analyze mode.\n"
    if condition == "legacy_plugin":
        return legacy_dir / "skills", "Use $pingouin-stat as the main analysis workflow.\n"
    if condition == "competitor":
        if not args.competitor_plugin:
            raise SystemExit("--competitor-plugin is required when condition includes competitor")
        root = args.competitor_plugin.resolve()
        skills_root = root / "skills" if (root / "skills").is_dir() else root
        return skills_root, (
            f"Use {args.competitor_command.strip()}.\n" if args.competitor_command.strip() else "Use the installed competitor skill.\n"
        )
    raise SystemExit(f"Unknown condition: {condition}")


def build_prompt(task: dict[str, Any], dataset_name: str, trigger: str) -> str:
    required_format = task.get("scoring", {}).get("format") or task.get("expected_output", "")
    return f"""{trigger}Complete the following statistical analysis using the local file `data/{dataset_name}`.

Data description:
{task.get('data_description', '')}

Research task:
{task['problem']}

Required answer format or expectations:
{required_format}

Use the actual data and execute the analysis. Provide the requested final values, a justified method,
and create the same compact deliverable expected in every condition under `analysis/`: runnable code
in `analysis/src/analyze.py`, machine-readable result tables in `analysis/outputs/tables/`, and a
standalone report in `analysis/report/results.md`. Include the required answer tags in the final chat
answer. Keep that chat answer concise. Do not ask follow-up questions when the data resolves them.
"""


def successful_trace(path: Path) -> bool:
    events = read_jsonl(path)
    return any(event.get("type") == "turn.completed" for event in events) and not any(
        event.get("type") in {"turn.failed", "turn.cancelled"} for event in events
    )


def seed_codex_home(codex_home: Path, skills_root: Path | None) -> None:
    codex_home.mkdir(parents=True, exist_ok=True)
    source_auth = Path.home() / ".codex" / "auth.json"
    if not source_auth.exists():
        raise SystemExit("Codex authentication is unavailable. Run `codex login` first.")
    shutil.copy2(source_auth, codex_home / "auth.json")
    if skills_root is None:
        return
    destination = codex_home / "skills"
    destination.mkdir(parents=True, exist_ok=True)
    for skill_dir in sorted(skills_root.iterdir()):
        if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
            shutil.copytree(skill_dir, destination / skill_dir.name, dirs_exist_ok=True)
    references = skills_root.parent / "references"
    if references.is_dir():
        shutil.copytree(references, codex_home / "references", dirs_exist_ok=True)
        # Codex may present an installed skill through a synthetic `.system` root.
        # Provide the same references there so repository-relative links still resolve.
        for skill_dir in sorted(destination.iterdir()):
            if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                alias = destination / ".system" / skill_dir.name / "references"
                shutil.copytree(references, alias, dirs_exist_ok=True)


def provider_config_args() -> list[str]:
    config_path = Path.home() / ".codex" / "config.toml"
    if not config_path.exists():
        return []
    config = tomllib.loads(config_path.read_text(encoding="utf-8"))
    provider_name = config.get("model_provider")
    providers = config.get("model_providers")
    if not isinstance(provider_name, str) or not isinstance(providers, dict):
        return []
    provider = providers.get(provider_name)
    if not isinstance(provider, dict):
        return []

    def toml_value(value: Any) -> str:
        if isinstance(value, bool):
            return "true" if value else "false"
        return json.dumps(value)

    args = ["--config", f"model_provider={toml_value(provider_name)}"]
    allowed = ("name", "base_url", "wire_api", "requires_openai_auth", "env_key")
    for key in allowed:
        if key in provider and isinstance(provider[key], (str, bool)):
            args.extend(
                ["--config", f"model_providers.{provider_name}.{key}={toml_value(provider[key])}"]
            )
    return args


def run_cell(
    task: dict[str, Any],
    condition: str,
    repetition: int,
    run_dir: Path,
    skills_root: Path | None,
    trigger: str,
    args: argparse.Namespace,
) -> dict[str, Any]:
    cell = f"{task['id']}__r{repetition:02d}"
    trace_dir = run_dir / "traces" / condition
    workspace = run_dir / "workspaces" / condition / cell
    codex_home = run_dir / "homes" / condition / cell / ".codex"
    trace_path = trace_dir / f"{cell}.jsonl"
    stderr_path = trace_dir / f"{cell}.stderr.txt"
    trace_dir.mkdir(parents=True, exist_ok=True)
    if trace_path.exists() and successful_trace(trace_path) and not args.force:
        return {"status": "skipped", "condition": condition, "task": task["id"], "repetition": repetition}

    shutil.rmtree(workspace, ignore_errors=True)
    shutil.rmtree(codex_home.parent, ignore_errors=True)
    (workspace / "data").mkdir(parents=True, exist_ok=True)
    source = BENCHMARK_ROOT / task["dataset"]
    destination = workspace / "data" / source.name
    shutil.copy2(source, destination)
    prompt = build_prompt(task, source.name, trigger)
    (workspace / "task.md").write_text(prompt, encoding="utf-8")
    seed_codex_home(codex_home, skills_root)

    command = [
        "codex",
        "exec",
        "--json",
        "--ephemeral",
        "--ignore-user-config",
        "--skip-git-repo-check",
        "--ignore-rules",
        "--cd",
        str(workspace),
        "--sandbox",
        "workspace-write",
        "--config",
        'approval_policy="never"',
        "--config",
        f'model_reasoning_effort="{args.effort}"',
        "--model",
        args.model,
    ]
    command.extend(provider_config_args())
    command.append(prompt)
    started = time.monotonic()
    timed_out = False
    with trace_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        try:
            completed = subprocess.run(
                command,
                cwd=workspace,
                text=True,
                stdout=stdout,
                stderr=stderr,
                env={**os.environ, "CODEX_HOME": str(codex_home)},
                timeout=args.timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            timed_out = True
            completed = subprocess.CompletedProcess(command, returncode=124)
    seconds = round(time.monotonic() - started, 3)
    events = read_jsonl(trace_path)
    completed_event = next((event for event in reversed(events) if event.get("type") == "turn.completed"), None)
    failed_event = next(
        (event for event in reversed(events) if event.get("type") in {"turn.failed", "turn.cancelled"}),
        None,
    )
    invalid_result = timed_out or completed.returncode != 0 or completed_event is None or failed_event is not None
    failure_text = json.dumps(failed_event or {}, ensure_ascii=False).casefold()
    return {
        "status": "completed" if completed.returncode == 0 and not invalid_result else "failed",
        "condition": condition,
        "task": task["id"],
        "repetition": repetition,
        "exit_code": completed.returncode,
        "seconds": seconds,
        "trace": str(trace_path.relative_to(run_dir)),
        "stderr": str(stderr_path.relative_to(run_dir)),
        "workspace": str(workspace.relative_to(run_dir)),
        "terminal_reason": (failed_event or {}).get("type") or ("completed" if completed_event else "missing"),
        "result_error": invalid_result,
        "failure_kind": (
            "timeout" if timed_out
            else
            "authentication" if "auth" in failure_text or "login" in failure_text
            else "provider_or_agent" if invalid_result
            else None
        ),
    }


def main() -> None:
    args = parse_args()
    if args.repeats < 1:
        raise SystemExit("--repeats must be at least 1")
    conditions = tuple(part.strip() for part in args.conditions.split(",") if part.strip())
    tasks = load_tasks(args.task_id, args.limit)
    run_id = args.run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = COMPARISON_ROOT / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    legacy_dir = COMPARISON_ROOT / "runtime" / f"legacy-{args.legacy_commit}"
    if "legacy_plugin" in conditions:
        export_legacy_plugin(args.legacy_commit, legacy_dir)

    metadata = {
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "runner": "codex-cli",
        "codex_version": subprocess.check_output(["codex", "--version"], text=True).strip(),
        "effort": args.effort,
        "repeats": args.repeats,
        "seed": args.seed,
        "conditions": conditions,
        "task_ids": [task["id"] for task in tasks],
        "current_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip(),
        "legacy_commit": args.legacy_commit if "legacy_plugin" in conditions else None,
        "competitor_plugin": str(args.competitor_plugin.resolve()) if args.competitor_plugin else None,
        "competitor_command": args.competitor_command or None,
        "sandbox": "workspace-write",
        "approval_policy": "never",
        "user_config": "ignored_except_model_provider",
        "timeout_seconds_per_run": args.timeout_seconds,
    }
    metadata_path = run_dir / "metadata.json"
    if metadata_path.exists() and not args.force:
        existing = json.loads(metadata_path.read_text(encoding="utf-8"))
        immutable = ("model", "effort", "repeats", "seed", "conditions", "task_ids")
        if any(existing.get(key) != metadata.get(key) for key in immutable):
            raise SystemExit("Run metadata differs. Use a new --run-id or the original arguments.")
    else:
        metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    log_path = run_dir / "run_log.jsonl"
    for repetition in range(1, args.repeats + 1):
        for task in tasks:
            order = list(conditions)
            random.Random(args.seed + repetition * 100003 + sum(map(ord, task["id"]))).shuffle(order)
            for condition in order:
                skills_root, trigger = condition_spec(condition, args, legacy_dir)
                print(f"[{task['id']} r{repetition:02d}] {condition}", flush=True)
                row = run_cell(task, condition, repetition, run_dir, skills_root, trigger, args)
                with log_path.open("a", encoding="utf-8") as log:
                    log.write(json.dumps(row, ensure_ascii=False) + "\n")
                if row.get("terminal_reason") == "api_error" or row.get("failure_kind") == "authentication":
                    print("Provider authentication/API error; stopping so the run can be resumed.", file=sys.stderr)
                    print(run_dir)
                    raise SystemExit(2)
    print(run_dir)


if __name__ == "__main__":
    main()
