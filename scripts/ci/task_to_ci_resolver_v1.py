from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


SPEC_PATH = Path("docs/contract/task_to_ci_mapping_v1.md")


@dataclass(frozen=True)
class MappingEntry:
    pattern: str
    level: str
    guards: List[str]
    pytest: List[str]
    workflows: List[str]


def _strip_list_item(value: str) -> Optional[str]:
    item = value.strip()
    if not item or item.lower() == "none":
        return None
    return item


def _normalize_level(level: str) -> str:
    if level == "p0_autotest":
        return "p0"
    return level


def parse_mapping_spec(text: str) -> List[MappingEntry]:
    entries: List[MappingEntry] = []
    current: Optional[MappingEntry] = None
    guards: List[str] = []
    pytest: List[str] = []
    workflows: List[str] = []
    pattern = ""
    level = ""
    current_section: Optional[str] = None

    lines = text.splitlines()
    for line in lines:
        raw = line.strip()
        if raw.startswith("### "):
            if pattern:
                entries.append(
                    MappingEntry(
                        pattern=pattern,
                        level=_normalize_level(level),
                        guards=guards,
                        pytest=pytest,
                        workflows=workflows,
                    )
                )
            pattern = ""
            level = ""
            guards = []
            pytest = []
            workflows = []
            current_section = None
            continue

        if raw.startswith("pattern:"):
            pattern = raw.split(":", 1)[1].strip()
            current_section = None
            continue
        if raw.startswith("level:"):
            level = raw.split(":", 1)[1].strip()
            current_section = None
            continue
        if raw == "guards:":
            current_section = "guards"
            continue
        if raw == "pytest:":
            current_section = "pytest"
            continue
        if raw == "workflows:":
            current_section = "workflows"
            continue

        if raw.startswith("-") and current_section:
            item = _strip_list_item(raw.lstrip("-").strip())
            if item is None:
                continue
            if current_section == "guards":
                guards.append(item)
            elif current_section == "pytest":
                pytest.append(item)
            elif current_section == "workflows":
                workflows.append(item)

    if pattern:
        entries.append(
            MappingEntry(
                pattern=pattern,
                level=_normalize_level(level),
                guards=guards,
                pytest=pytest,
                workflows=workflows,
            )
        )

    return entries


def resolve_task(task_id: str, spec_path: Path = SPEC_PATH) -> dict:
    if not spec_path.is_file():
        raise SystemExit("missing_spec")
    text = spec_path.read_text(encoding="utf-8")
    entries = parse_mapping_spec(text)
    for entry in entries:
        if re.search(entry.pattern, task_id):
            return {
                "ci_level": entry.level,
                "guards": entry.guards,
                "pytest_paths": entry.pytest,
                "workflows": entry.workflows,
            }
    return {"ci_level": "smoke", "guards": [], "pytest_paths": [], "workflows": []}


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: task_to_ci_resolver_v1.py <TASK_ID>", file=sys.stderr)
        return 2
    task_id = sys.argv[1]
    result = resolve_task(task_id)
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
