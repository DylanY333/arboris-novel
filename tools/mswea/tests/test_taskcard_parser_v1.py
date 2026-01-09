from pathlib import Path

import pytest

from tools.mswea.mswea_core.roadmap.taskcard_parser_v1 import parse_taskcard


def _write(path: Path, payload: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload, encoding="utf-8")
    return path


def test_parse_taskcard_with_title_and_evidence(tmp_path: Path) -> None:
    payload = """
# TaskCard: MSWEA-ROADMAP-R7-001
Title: Auto Weekly Policy v1
Evidence: ./scripts/guards/mswea_roadmap_r7_001_v1_run_all.sh; echo "exit=$?"
"""
    path = _write(tmp_path / "MSWEA-ROADMAP-R7-001.md", payload)

    info = parse_taskcard(path)
    assert info.task_id == "MSWEA-ROADMAP-R7-001"
    assert info.title == "Auto Weekly Policy v1"
    assert info.evidence_command.startswith("./scripts/guards/mswea_roadmap_r7_001_v1_run_all.sh")


def test_parse_taskcard_block_with_evidence_command(tmp_path: Path) -> None:
    payload = """
# MSWEA-ROADMAP-R7-002

Evidence Command Pack
```bash
./scripts/guards/mswea_roadmap_r7_002_v1_run_all.sh; echo "exit=$?"
```
"""
    path = _write(tmp_path / "MSWEA-ROADMAP-R7-002.md", payload)

    info = parse_taskcard(path)
    assert info.task_id == "MSWEA-ROADMAP-R7-002"
    assert info.title == "MSWEA-ROADMAP-R7-002"
    assert info.evidence_command.startswith("./scripts/guards/mswea_roadmap_r7_002_v1_run_all.sh")


def test_parse_taskcard_requires_id(tmp_path: Path) -> None:
    payload = """
# TaskCard: Missing ID
"""
    path = _write(tmp_path / "missing.md", payload)

    with pytest.raises(ValueError, match="task_id not found"):
        parse_taskcard(path)
