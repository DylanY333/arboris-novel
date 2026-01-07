import json
from pathlib import Path

from tools.mswea.mswea_core.evolution.proposal_generator_v1 import generate_proposals


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_proposal_generator_creates_files(tmp_path):
    evolution_dir = tmp_path / "artifacts" / "mswea" / "evolution"
    evolution_dir.mkdir(parents=True, exist_ok=True)
    _write_json(evolution_dir / "failure_patterns_v1.json", {"schema_version": "failure_patterns_v1"})
    _write_json(evolution_dir / "drift_report_v1.json", {"schema_version": "drift_report_v1"})

    index = generate_proposals(str(tmp_path))

    proposals_dir = evolution_dir / "proposals"
    index_path = proposals_dir / "proposals_index_v1.json"
    assert index_path.exists()

    proposals = index["proposals"]
    assert proposals
    proposal_id = proposals[0]["proposal_id"]
    proposal_json = proposals_dir / f"proposal_{proposal_id}.json"
    proposal_md = proposals_dir / f"proposal_{proposal_id}.md"
    assert proposal_json.exists()
    assert proposal_md.exists()

    payload = json.loads(proposal_json.read_text(encoding="utf-8"))
    assert payload["requires_human_approval"] is True


def test_proposal_generator_deterministic(tmp_path):
    evolution_dir = tmp_path / "artifacts" / "mswea" / "evolution"
    evolution_dir.mkdir(parents=True, exist_ok=True)
    _write_json(evolution_dir / "failure_patterns_v1.json", {"schema_version": "failure_patterns_v1"})
    _write_json(evolution_dir / "drift_report_v1.json", {"schema_version": "drift_report_v1"})

    first = generate_proposals(str(tmp_path))
    second = generate_proposals(str(tmp_path))

    assert first == second
