import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.ci.task_to_ci_resolver_v1 import resolve_task  # noqa: E402


def test_ns_pe_p0_mapping_deterministic():
    task_id = "NS-PE-911"
    first = resolve_task(task_id)
    second = resolve_task(task_id)
    assert first == second
    assert first["ci_level"] == "p0"
    assert "scripts/guards/ns_p0_autotest_v1_run_all.sh" in first["guards"]
    assert "backend/tests/prompt_engine/" in first["pytest_paths"]
    assert "p0_autotest" in first["workflows"]


def test_ns_ux_smoke_mapping():
    task_id = "NS-UX-126"
    result = resolve_task(task_id)
    assert result["ci_level"] == "smoke"
    assert "scripts/guards/ns_ux_.*_run_all.sh" in result["guards"]
    assert "frontend/tests/" in result["pytest_paths"]


def test_ns_qa_db_matrix_mapping():
    task_id = "NS-QA-DB-001"
    result = resolve_task(task_id)
    assert result["ci_level"] == "full"
    assert "scripts/guards/ns_qa_db_.*_run_all.sh" in result["guards"]
    assert "backend/tests/qa/db/" in result["pytest_paths"]
    assert "dbqa_matrix" in result["workflows"]


def test_missing_spec_fails(tmp_path):
    missing = tmp_path / "missing.md"
    with pytest.raises(SystemExit):
        resolve_task("NS-PE-911", spec_path=missing)
