from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

TASK_ID_RE = re.compile(r"\b([A-Z]{2,}-[A-Z0-9-]+)\b")


@dataclass(frozen=True)
class TaskCardInfo:
    task_id: str
    title: Optional[str]
    evidence_command: Optional[str]


def _extract_task_id(text: str) -> Optional[str]:
    match = TASK_ID_RE.search(text)
    if match:
        return match.group(1)
    return None


def _extract_title(lines: list[str]) -> Optional[str]:
    for line in lines:
        stripped = line.strip()
        if stripped.lower().startswith("title:"):
            return stripped.split(":", 1)[1].strip() or None
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip() or None
    return None


def _extract_evidence_command(lines: list[str]) -> Optional[str]:
    for line in lines:
        stripped = line.strip()
        if stripped.lower().startswith("evidence:"):
            return stripped.split(":", 1)[1].strip() or None
    for idx, line in enumerate(lines):
        if line.strip().lower().startswith("evidence command"):
            in_fence = False
            for follow in lines[idx + 1 : idx + 8]:
                stripped = follow.strip()
                if stripped.startswith("```"):
                    in_fence = not in_fence
                    continue
                if not stripped:
                    continue
                if in_fence:
                    return stripped
    return None


def parse_taskcard(path: str | Path) -> TaskCardInfo:
    content = Path(path).read_text(encoding="utf-8")
    lines = content.splitlines()
    task_id = _extract_task_id(content)
    if not task_id:
        raise ValueError("task_id not found")

    return TaskCardInfo(
        task_id=task_id,
        title=_extract_title(lines),
        evidence_command=_extract_evidence_command(lines),
    )
