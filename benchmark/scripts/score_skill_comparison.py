#!/usr/bin/env python3
"""Extract hard metrics and aggregate blind pairwise skill-comparison scores."""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

from comparison_common import CONDITION_LABELS, CRITERIA, assistant_content, final_text, read_jsonl


HARD_FIELDS = (
    "input_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
    "output_tokens",
    "reasoning_output_tokens",
    "total_tokens",
    "cost_usd",
    "seconds",
    "agent_steps",
    "reasoning_blocks",
    "tool_rounds",
    "tool_calls",
    "unique_tools",
    "failed_tool_results",
    "repeated_identical_tool_calls",
    "artifact_files",
    "artifact_bytes",
)


def load_tasks() -> dict[str, dict[str, Any]]:
    tasks_path = Path(__file__).resolve().parents[1] / "tasks" / "tasks.jsonl"
    return {
        task["id"]: task
        for task in (json.loads(line) for line in tasks_path.read_text(encoding="utf-8").splitlines() if line.strip())
    }


def exact_answer_score(text: str, task: dict[str, Any]) -> float | None:
    gold = task.get("gold")
    if not gold:
        return None
    tolerance = float(task.get("scoring", {}).get("tolerance", 0.02))
    occurrences: dict[str, list[str]] = defaultdict(list)
    for name, value in re.findall(r"@([A-Za-z0-9_]+)\[([^\]]*)\]", text):
        occurrences[name].append(value.strip())
    used: dict[str, int] = defaultdict(int)
    passed = 0
    for name, expected in gold:
        index = used[name]
        used[name] += 1
        values = occurrences.get(name, [])
        if index >= len(values):
            continue
        actual = values[index]
        try:
            matches = abs(float(actual) - float(expected)) <= tolerance
        except ValueError:
            matches = actual.casefold() == str(expected).strip().casefold()
        passed += int(matches)
    return passed / len(gold)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    return parser.parse_args()


def terminal_usage(events: list[dict[str, Any]]) -> dict[str, Any]:
    completed = next((event for event in reversed(events) if event.get("type") == "turn.completed"), {})
    if completed:
        usage = completed.get("usage") if isinstance(completed.get("usage"), dict) else {}
        return {
            "input_tokens": int(usage.get("input_tokens") or 0),
            "cache_creation_input_tokens": int(usage.get("cache_write_input_tokens") or 0),
            "cache_read_input_tokens": int(usage.get("cached_input_tokens") or 0),
            "output_tokens": int(usage.get("output_tokens") or 0),
            "reasoning_output_tokens": int(usage.get("reasoning_output_tokens") or 0),
            "cost_usd": 0.0,
            "completed": True,
            "terminal_reason": "completed",
        }
    result = next((event for event in reversed(events) if event.get("type") == "result"), {})
    usage = result.get("usage") if isinstance(result.get("usage"), dict) else {}
    return {
        "input_tokens": int(usage.get("input_tokens") or 0),
        "cache_creation_input_tokens": int(usage.get("cache_creation_input_tokens") or 0),
        "cache_read_input_tokens": int(usage.get("cache_read_input_tokens") or 0),
        "output_tokens": int(usage.get("output_tokens") or 0),
        "reasoning_output_tokens": int(usage.get("reasoning_output_tokens") or 0),
        "cost_usd": float(result.get("total_cost_usd") or 0),
        "completed": not bool(result.get("is_error")) and result.get("type") == "result",
        "terminal_reason": result.get("terminal_reason") or result.get("stop_reason") or "",
    }


def trace_metrics(trace: Path, workspace: Path, seconds: float, task: dict[str, Any]) -> dict[str, Any]:
    events = read_jsonl(trace)
    usage = terminal_usage(events)
    tool_signatures = []
    tool_names = []
    agent_steps = 0
    reasoning_blocks = 0
    tool_rounds = 0
    failed_tool_results = 0
    in_tool_round = False
    codex_tool_types = {"command_execution", "file_change", "web_search", "mcp_tool_call"}
    for event in events:
        content = assistant_content(event)
        if content:
            agent_steps += 1
        has_tool = False
        for item in content:
            if item.get("type") in {"thinking", "redacted_thinking"}:
                reasoning_blocks += 1
            if item.get("type") in {"tool_use", "server_tool_use"}:
                has_tool = True
                name = str(item.get("name") or "unknown")
                tool_names.append(name)
                tool_signatures.append((name, json.dumps(item.get("input"), sort_keys=True, default=str)))
        tool_rounds += int(has_tool)
        codex_item = event.get("item") if isinstance(event.get("item"), dict) else {}
        codex_type = str(codex_item.get("type") or "")
        if event.get("type") == "item.completed" and codex_type == "agent_message":
            agent_steps += 1
            in_tool_round = False
        elif event.get("type") == "item.completed" and codex_type == "reasoning":
            reasoning_blocks += 1
        elif event.get("type") == "item.started" and codex_type in codex_tool_types:
            if not in_tool_round:
                tool_rounds += 1
                in_tool_round = True
            tool_names.append(codex_type)
            signature_value = {
                key: codex_item.get(key)
                for key in ("command", "query", "server", "tool", "arguments", "changes")
                if key in codex_item
            }
            tool_signatures.append((codex_type, json.dumps(signature_value, sort_keys=True, default=str)))
        elif event.get("type") == "item.completed" and codex_type in codex_tool_types:
            failed_tool_results += int(
                codex_item.get("status") in {"failed", "error"}
                or (codex_type == "command_execution" and codex_item.get("exit_code") not in {None, 0})
            )
        if event.get("type") == "user":
            message = event.get("message")
            content_value = message.get("content") if isinstance(message, dict) else None
            if isinstance(content_value, list):
                failed_tool_results += sum(
                    1 for item in content_value if isinstance(item, dict) and item.get("type") == "tool_result" and item.get("is_error")
                )
    counts = Counter(tool_signatures)
    artifact_files = 0
    artifact_bytes = 0
    if workspace.exists():
        for path in workspace.rglob("*"):
            relative = path.relative_to(workspace)
            if (
                path.is_file()
                and not any(part.startswith(".") for part in relative.parts)
                and relative.parts[0] != "data"
                and path.name != "task.md"
            ):
                artifact_files += 1
                artifact_bytes += path.stat().st_size
    # Provider input totals already include their cached subset.
    total_tokens = usage["input_tokens"] + usage["cache_creation_input_tokens"] + usage["output_tokens"]
    return {
        **usage,
        "total_tokens": total_tokens,
        "seconds": seconds,
        "agent_steps": agent_steps,
        "reasoning_blocks": reasoning_blocks,
        "tool_rounds": tool_rounds,
        "tool_calls": len(tool_names),
        "unique_tools": len(set(tool_names)),
        "failed_tool_results": failed_tool_results,
        "repeated_identical_tool_calls": sum(count - 1 for count in counts.values() if count > 1),
        "artifact_files": artifact_files,
        "artifact_bytes": artifact_bytes,
        "exact_answer_score": exact_answer_score(final_text(events), task),
    }


def latest_log_rows(run_dir: Path) -> dict[tuple[str, str, int], dict[str, Any]]:
    rows = {}
    for row in read_jsonl(run_dir / "run_log.jsonl"):
        key = (str(row.get("condition")), str(row.get("task")), int(row.get("repetition") or 0))
        rows[key] = row
    return rows


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def hard_scores(run_dir: Path, metadata: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    log_rows = latest_log_rows(run_dir)
    tasks = load_tasks()
    rows = []
    for condition in metadata["conditions"]:
        for task in metadata["task_ids"]:
            for repetition in range(1, int(metadata["repeats"]) + 1):
                key = (condition, task, repetition)
                log = log_rows.get(key, {})
                cell = f"{task}__r{repetition:02d}"
                trace = run_dir / "traces" / condition / f"{cell}.jsonl"
                workspace = run_dir / "workspaces" / condition / cell
                if not trace.exists():
                    continue
                metrics = trace_metrics(trace, workspace, float(log.get("seconds") or 0), tasks[task])
                rows.append({"condition": condition, "task": task, "repetition": repetition, **metrics})

    summaries = []
    for condition in metadata["conditions"]:
        subset = [row for row in rows if row["condition"] == condition]
        if not subset:
            continue
        summary = {
            "condition": condition,
            "n": len(subset),
            "completion_rate": round(mean(float(row["completed"]) for row in subset), 4),
        }
        exact_scores = [float(row["exact_answer_score"]) for row in subset if row["exact_answer_score"] is not None]
        summary["mean_exact_answer_score"] = round(mean(exact_scores), 4) if exact_scores else ""
        for field in HARD_FIELDS:
            summary[f"mean_{field}"] = round(mean(float(row[field]) for row in subset), 4)
        summaries.append(summary)

    paired = []
    by_cell = {(row["task"], row["repetition"], row["condition"]): row for row in rows}
    conditions = list(metadata["conditions"])
    for left_index, left in enumerate(conditions):
        for right in conditions[left_index + 1 :]:
            for task in metadata["task_ids"]:
                for repetition in range(1, int(metadata["repeats"]) + 1):
                    a = by_cell.get((task, repetition, left))
                    b = by_cell.get((task, repetition, right))
                    if not a or not b:
                        continue
                    row = {"condition_a": left, "condition_b": right, "task": task, "repetition": repetition}
                    for field in HARD_FIELDS:
                        row[f"delta_{field}"] = round(float(a[field]) - float(b[field]), 4)
                    if a["exact_answer_score"] is not None and b["exact_answer_score"] is not None:
                        row["delta_exact_answer_score"] = round(
                            float(a["exact_answer_score"]) - float(b["exact_answer_score"]), 4
                        )
                    else:
                        row["delta_exact_answer_score"] = ""
                    paired.append(row)
    return rows, summaries, paired


def percentile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return math.nan
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def paired_summary(rows: list[dict[str, Any]], seed: int, samples: int = 10000) -> list[dict[str, Any]]:
    fields = ("exact_answer_score", *HARD_FIELDS)
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[(row["condition_a"], row["condition_b"])].append(row)
    output = []
    for (condition_a, condition_b), pair_rows in sorted(grouped.items()):
        for field in fields:
            key = f"delta_{field}"
            by_task: dict[str, list[float]] = defaultdict(list)
            for row in pair_rows:
                if row.get(key) not in {None, ""}:
                    by_task[row["task"]].append(float(row[key]))
            task_means = [mean(values) for values in by_task.values()]
            if not task_means:
                continue
            rng = random.Random(seed + sum(map(ord, f"{condition_a}:{condition_b}:{field}")))
            draws = [
                mean(rng.choice(task_means) for _ in task_means)
                for _ in range(samples)
            ]
            output.append(
                {
                    "condition_a": condition_a,
                    "condition_b": condition_b,
                    "metric": field,
                    "tasks": len(task_means),
                    "mean_delta_a_minus_b": round(mean(task_means), 4),
                    "ci95_low": round(percentile(draws, 0.025), 4),
                    "ci95_high": round(percentile(draws, 0.975), 4),
                }
            )
    return output


def soft_scores(run_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows = []
    totals: dict[tuple[str, str], list[float]] = defaultdict(list)
    for record in read_jsonl(run_dir / "judge_records.jsonl"):
        decision = record.get("decision")
        if not record.get("valid") or not isinstance(decision, dict):
            continue
        for criterion in CRITERIA:
            winner = decision.get(criterion)
            if winner not in {"A", "B", "tie"}:
                continue
            a = record["condition_a"]
            b = record["condition_b"]
            points_a = 0.5 if winner == "tie" else float(winner == "A")
            points_b = 1.0 - points_a
            rows.append(
                {
                    "judgment_id": record["judgment_id"],
                    "task": record["task"],
                    "repetition": record["repetition"],
                    "pass": record["pass"],
                    "criterion": criterion,
                    "condition_a": a,
                    "condition_b": b,
                    "winner": winner,
                    "points_a": points_a,
                    "points_b": points_b,
                }
            )
            totals[(a, criterion)].append(points_a)
            totals[(b, criterion)].append(points_b)
    summaries = []
    for (condition, criterion), points in sorted(totals.items()):
        summaries.append(
            {
                "condition": condition,
                "criterion": criterion,
                "comparisons": len(points),
                "points": round(sum(points), 3),
                "point_rate": round(mean(points), 4),
            }
        )
    return rows, summaries


def judge_order_consistency(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, int, str, str, str], list[str]] = defaultdict(list)
    for row in rows:
        condition_a = row["condition_a"]
        condition_b = row["condition_b"]
        winner = row["winner"]
        canonical_pair = tuple(sorted((condition_a, condition_b)))
        if winner == "tie":
            canonical_winner = "tie"
        else:
            canonical_winner = condition_a if winner == "A" else condition_b
        key = (row["task"], int(row["repetition"]), canonical_pair[0], canonical_pair[1], row["criterion"])
        grouped[key].append(canonical_winner)
    output = []
    for (task, repetition, left, right, criterion), winners in sorted(grouped.items()):
        if len(winners) < 2:
            continue
        output.append(
            {
                "task": task,
                "repetition": repetition,
                "condition_left": left,
                "condition_right": right,
                "criterion": criterion,
                "judgments": len(winners),
                "consistent": len(set(winners)) == 1,
                "canonical_winners": ";".join(winners),
            }
        )
    return output


def fmt(value: Any, digits: int = 2) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "NA"
    return "NA" if math.isnan(number) else f"{number:.{digits}f}"


def write_summary(run_dir: Path, metadata: dict[str, Any], hard: list[dict[str, Any]], soft: list[dict[str, Any]]) -> None:
    overall = {row["condition"]: row for row in soft if row["criterion"] == "overall"}
    judge_path = run_dir / "judge_metadata.json"
    judge = json.loads(judge_path.read_text(encoding="utf-8")) if judge_path.exists() else {}
    lines = [
        "# Skill Capability Comparison Results",
        "",
        f"- Model: `{metadata['model']}` at `{metadata['effort']}` effort",
        f"- Tasks: {len(metadata['task_ids'])}",
        f"- Repetitions: {metadata['repeats']}",
        f"- Current commit: `{metadata['current_commit']}`",
        f"- Legacy commit: `{metadata.get('legacy_commit') or 'not used'}`",
        f"- Judge: `{judge.get('model', 'not run')}` at `{judge.get('effort', 'NA')}` effort; "
        f"`{judge.get('passes', 0)}` presentation passes",
        "",
        "## Hard Metrics",
        "",
        "| Condition | n | Complete | Exact score | Tokens | Output tokens | Reasoning tokens | Tool calls | Agent steps | Reasoning blocks | Seconds | Cost USD |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in hard:
        lines.append(
            f"| {CONDITION_LABELS.get(row['condition'], row['condition'])} | {row['n']} | "
            f"{fmt(100 * row['completion_rate'], 1)}% | {fmt(100 * float(row['mean_exact_answer_score']), 1) + '%' if row['mean_exact_answer_score'] != '' else 'NA'} | "
            f"{fmt(row['mean_total_tokens'], 0)} | "
            f"{fmt(row['mean_output_tokens'], 0)} | {fmt(row['mean_reasoning_output_tokens'], 0)} | "
            f"{fmt(row['mean_tool_calls'])} | "
            f"{fmt(row['mean_agent_steps'])} | {fmt(row['mean_reasoning_blocks'])} | "
            f"{fmt(row['mean_seconds'])} | {fmt(row['mean_cost_usd'], 4)} |"
        )
    lines.extend(
        [
            "",
            "## Blind Pairwise Quality",
            "",
            "| Condition | Overall comparisons | Overall points | Overall point rate |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for condition in metadata["conditions"]:
        row = overall.get(condition)
        if row:
            lines.append(
                f"| {CONDITION_LABELS.get(condition, condition)} | {row['comparisons']} | "
                f"{fmt(row['points'])} | {fmt(100 * row['point_rate'], 1)}% |"
            )
        else:
            lines.append(f"| {CONDITION_LABELS.get(condition, condition)} | 0 | NA | NA |")
    lines.extend(
        [
            "",
            "## Interpretation Limits",
            "",
            "Token use and quality are reported separately; no arbitrary combined score is used. "
            "Reasoning blocks count only provider-exposed trace blocks and do not reveal or estimate hidden chain-of-thought. "
            "Treat results as model-, task-, version-, and judge-specific. Use multiple repetitions and inspect failures before drawing conclusions.",
            "",
        ]
    )
    (run_dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    run_dir = args.run_dir.resolve()
    metadata = json.loads((run_dir / "metadata.json").read_text(encoding="utf-8"))
    metrics, hard_summary, paired = hard_scores(run_dir, metadata)
    pairwise, soft_summary = soft_scores(run_dir)
    paired_aggregate = paired_summary(paired, int(metadata.get("seed") or 0))
    order_consistency = judge_order_consistency(pairwise)
    write_csv(run_dir / "metrics.csv", metrics, ["condition", "task", "repetition", "completed", "terminal_reason", "exact_answer_score", *HARD_FIELDS])
    hard_fields = ["condition", "n", "completion_rate", "mean_exact_answer_score", *[f"mean_{field}" for field in HARD_FIELDS]]
    write_csv(run_dir / "hard_summary.csv", hard_summary, hard_fields)
    paired_fields = ["condition_a", "condition_b", "task", "repetition", "delta_exact_answer_score", *[f"delta_{field}" for field in HARD_FIELDS]]
    write_csv(run_dir / "paired_differences.csv", paired, paired_fields)
    write_csv(
        run_dir / "paired_summary.csv",
        paired_aggregate,
        ["condition_a", "condition_b", "metric", "tasks", "mean_delta_a_minus_b", "ci95_low", "ci95_high"],
    )
    write_csv(
        run_dir / "pairwise_scores.csv",
        pairwise,
        ["judgment_id", "task", "repetition", "pass", "criterion", "condition_a", "condition_b", "winner", "points_a", "points_b"],
    )
    write_csv(run_dir / "soft_summary.csv", soft_summary, ["condition", "criterion", "comparisons", "points", "point_rate"])
    write_csv(
        run_dir / "judge_order_consistency.csv",
        order_consistency,
        ["task", "repetition", "condition_left", "condition_right", "criterion", "judgments", "consistent", "canonical_winners"],
    )
    write_summary(run_dir, metadata, hard_summary, soft_summary)
    print(run_dir / "summary.md")


if __name__ == "__main__":
    main()
