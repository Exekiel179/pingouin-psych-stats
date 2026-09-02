#!/usr/bin/env python3
"""Shared parsing and anonymization helpers for the capability comparison."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable


BENCHMARK_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = BENCHMARK_ROOT.parent
COMPARISON_ROOT = BENCHMARK_ROOT / "comparison"

CONDITION_LABELS = {
    "baseline": "Baseline",
    "pingouin_analyst": "Pingouin Analyst",
    "legacy_plugin": "Legacy plugin",
    "competitor": "Competitor plugin",
}

CRITERIA = (
    "correctness",
    "method_design",
    "evidence_reporting",
    "interpretation",
    "usefulness",
    "overall",
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    events = []
    if not path.exists():
        return events
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            events.append(value)
    return events


def assistant_content(event: dict[str, Any]) -> list[dict[str, Any]]:
    if event.get("type") != "assistant":
        return []
    message = event.get("message")
    if not isinstance(message, dict):
        return []
    content = message.get("content")
    return [item for item in content if isinstance(item, dict)] if isinstance(content, list) else []


def final_text(events: Iterable[dict[str, Any]]) -> str:
    result_text = ""
    assistant_texts: list[str] = []
    for event in events:
        if event.get("type") == "result" and isinstance(event.get("result"), str):
            result_text = event["result"]
        item = event.get("item")
        if (
            event.get("type") == "item.completed"
            and isinstance(item, dict)
            and item.get("type") == "agent_message"
            and isinstance(item.get("text"), str)
        ):
            assistant_texts.append(item["text"])
        for item in assistant_content(event):
            if item.get("type") == "text" and isinstance(item.get("text"), str):
                assistant_texts.append(item["text"])
    return result_text.strip() or (assistant_texts[-1].strip() if assistant_texts else "")


def stable_int(*parts: object) -> int:
    raw = "\x1f".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")


def scrub_identity(text: str) -> str:
    replacements = (
        (r"(?i)pingouin[ -]analyst", "[analysis guidance]"),
        (r"(?i)pingouin[ -]psych[ -]stats", "[analysis guidance]"),
        (r"(?i)\bpg-(?:analyze|workflow|method|report|explore)\b", "[analysis command]"),
        (r"(?i)\$pingouin-analyst", "[analysis guidance]"),
    )
    for pattern, replacement in replacements:
        text = re.sub(pattern, replacement, text)
    return text


def collect_submission(workspace: Path, trace_path: Path, max_chars: int = 30000) -> str:
    sections = ["## Final response\n\n" + final_text(read_jsonl(trace_path))]
    remaining = max_chars - len(sections[0])
    readable_suffixes = {".md", ".txt", ".py", ".csv", ".json"}
    candidates = []
    if workspace.exists():
        for path in workspace.rglob("*"):
            if path.is_file() and path.suffix.lower() in readable_suffixes:
                relative = path.relative_to(workspace)
                if (
                    any(part.startswith(".") for part in relative.parts)
                    or relative.parts[0] == "data"
                    or path.name == "task.md"
                ):
                    continue
                candidates.append(path)
    priority = {"results.md": 0, "README.md": 1, "analyze.py": 2}
    candidates.sort(key=lambda p: (priority.get(p.name, 3), str(p.relative_to(workspace))))
    for path in candidates:
        if remaining <= 0:
            break
        rel = path.relative_to(workspace)
        content = path.read_text(encoding="utf-8", errors="replace")
        block = f"\n\n## Artifact: {rel}\n\n{content}"
        block = block[:remaining]
        sections.append(block)
        remaining -= len(block)
    return scrub_identity("".join(sections))


def parse_result_json(text: str) -> dict[str, Any] | None:
    text = text.strip()
    try:
        value = json.loads(text)
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            return None
        try:
            value = json.loads(match.group(0))
        except json.JSONDecodeError:
            return None
        return value if isinstance(value, dict) else None
