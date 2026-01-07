#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _hash_id(payload: Dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:12]


def generate_proposals(root_dir: str) -> Dict[str, Any]:
    root = Path(root_dir)
    evolution_dir = root / "artifacts" / "mswea" / "evolution"
    patterns_path = evolution_dir / "failure_patterns_v1.json"
    drift_path = evolution_dir / "drift_report_v1.json"

    proposals_dir = evolution_dir / "proposals"
    proposals_dir.mkdir(parents=True, exist_ok=True)

    patterns = _load_json(patterns_path) if patterns_path.is_file() else {}
    drift = _load_json(drift_path) if drift_path.is_file() else {}

    proposal_entries: List[Dict[str, Any]] = []

    candidate = {
        "requires_human_approval": True,
        "risk_level": "MED",
        "suggested_change_paths": ["docs/mswea/standards/"],
        "evidence_refs": {
            "failure_patterns": str(patterns_path.relative_to(root))
            if patterns_path.exists()
            else "",
            "drift_report": str(drift_path.relative_to(root)) if drift_path.exists() else "",
        },
        "summary": "Review failure patterns and drift report for policy updates",
    }
    proposal_id = _hash_id(candidate)
    proposal = {"proposal_id": proposal_id, **candidate}
    proposal_entries.append(proposal)

    for entry in proposal_entries:
        proposal_path = proposals_dir / f"proposal_{entry['proposal_id']}.json"
        _write_json(proposal_path, entry)
        md_path = proposals_dir / f"proposal_{entry['proposal_id']}.md"
        md_lines = [
            "# Proposal",
            "",
            f"proposal_id: {entry['proposal_id']}",
            f"risk_level: {entry['risk_level']}",
            "",
            "## Summary",
            entry["summary"],
            "",
            "## Requires Human Approval",
            "true",
            "",
            "## Suggested Change Paths",
        ]
        for path in entry["suggested_change_paths"]:
            md_lines.append(f"- {path}")
        md_lines.extend(["", "## Evidence Refs"])
        for key, value in entry["evidence_refs"].items():
            md_lines.append(f"- {key}: {value}")
        md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    index = {
        "schema_version": "proposals_index_v1",
        "proposals": [
            {
                "proposal_id": entry["proposal_id"],
                "requires_human_approval": entry["requires_human_approval"],
                "risk_level": entry["risk_level"],
            }
            for entry in proposal_entries
        ],
    }
    _write_json(proposals_dir / "proposals_index_v1.json", index)

    return index


if __name__ == "__main__":
    generate_proposals(str(Path.cwd()))
