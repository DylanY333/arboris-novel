#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple


FAILURE_STATES = {"FAIL", "BLOCKED", "ASSUMPTION_BREAK"}


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _sorted_counts(items: Dict[str, int]) -> List[Dict[str, Any]]:
    return [
        {"name": name, "count": count}
        for name, count in sorted(
            items.items(), key=lambda item: (-item[1], item[0])
        )
    ]


def _sorted_int_counts(items: Dict[int, int]) -> List[Dict[str, Any]]:
    return [
        {"exit_code": code, "count": count}
        for code, count in sorted(
            items.items(), key=lambda item: (-item[1], str(item[0]))
        )
    ]


def mine_failure_patterns(repo_root: str) -> Dict[str, Any]:
    root = Path(repo_root)
    tasks_root = root / "artifacts" / "mswea" / "tasks"
    output_dir = root / "artifacts" / "mswea" / "evolution"
    output_dir.mkdir(parents=True, exist_ok=True)

    pack_paths = list(tasks_root.glob("**/policy_pack/pack_index.json"))

    by_result: Dict[str, int] = {}
    blockers: Dict[str, int] = {}
    exit_codes: Dict[int, int] = {}
    missing_refs: Dict[str, int] = {}

    for pack_path in pack_paths:
        pack = _load_json(pack_path)
        state = str(pack.get("state", ""))
        if state in FAILURE_STATES:
            by_result[state] = by_result.get(state, 0) + 1
        if state in FAILURE_STATES:
            try:
                exit_code = int(pack.get("exit_code", -1))
            except (TypeError, ValueError):
                exit_code = -1
            exit_codes[exit_code] = exit_codes.get(exit_code, 0) + 1

        for blocker in pack.get("blockers", []) or []:
            blocker = str(blocker)
            blockers[blocker] = blockers.get(blocker, 0) + 1

        evidence_refs = pack.get("evidence_refs", {}) or {}
        if isinstance(evidence_refs, dict):
            for key, value in evidence_refs.items():
                if value == "":
                    missing_refs[key] = missing_refs.get(key, 0) + 1

    payload = {
        "schema_version": "failure_patterns_v1",
        "totals": {"jobs": len(pack_paths)},
        "by_result": _sorted_counts(by_result),
        "blockers": _sorted_counts(blockers),
        "exit_codes": _sorted_int_counts(exit_codes),
        "missing_refs": _sorted_counts(missing_refs),
    }

    _write_json(output_dir / "failure_patterns_v1.json", payload)

    lines = ["# Failure Patterns v1", ""]
    lines.append(f"Total jobs: {len(pack_paths)}")

    def _section(title: str, items: List[Dict[str, Any]], key: str) -> None:
        lines.append("")
        lines.append(f"## {title}")
        if not items:
            lines.append("- (none)")
            return
        for item in items:
            lines.append(f"- {item[key]}: {item['count']}")

    _section("Results", payload["by_result"], "name")
    _section("Blockers", payload["blockers"], "name")
    _section("Exit Codes", payload["exit_codes"], "exit_code")
    _section("Missing Evidence Refs", payload["missing_refs"], "name")

    (output_dir / "failure_patterns_v1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return payload


if __name__ == "__main__":
    import sys

    root = sys.argv[1] if len(sys.argv) > 1 else str(Path.cwd())
    mine_failure_patterns(root)
