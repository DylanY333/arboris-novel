import json
from pathlib import Path

from tools.mswea.mswea_core.evolution.approval_gate_v1 import apply_approvals


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_approval_gate_marks_approved(tmp_path):
    root = tmp_path
    proposals_dir = root / "artifacts" / "mswea" / "evolution" / "proposals"
    proposals_dir.mkdir(parents=True, exist_ok=True)
    index = {
        "schema_version": "proposals_index_v1",
        "proposals": [
            {
                "proposal_id": "abc123",
                "requires_human_approval": True,
                "risk_level": "LOW",
            }
        ],
    }
    _write_json(proposals_dir / "proposals_index_v1.json", index)

    approvals_dir = root / "artifacts" / "mswea" / "evolution" / "approvals"
    approvals_dir.mkdir(parents=True, exist_ok=True)
    (approvals_dir / "APPROVE_abc123.txt").write_text("alice", encoding="utf-8")

    result = apply_approvals(str(root), approvals_dir)

    assert result["proposals"][0]["status"] == "APPROVED"
    assert (approvals_dir / "audit_log_v1.json").exists()
    assert (proposals_dir / "proposals_index_v1.approved.json").exists()


def test_approval_gate_does_not_touch_docs(tmp_path):
    root = tmp_path
    proposals_dir = root / "artifacts" / "mswea" / "evolution" / "proposals"
    proposals_dir.mkdir(parents=True, exist_ok=True)
    _write_json(
        proposals_dir / "proposals_index_v1.json",
        {"schema_version": "proposals_index_v1", "proposals": []},
    )

    approvals_dir = root / "artifacts" / "mswea" / "evolution" / "approvals"
    approvals_dir.mkdir(parents=True, exist_ok=True)

    apply_approvals(str(root), approvals_dir)

    docs_dir = root / "docs"
    assert not docs_dir.exists()
