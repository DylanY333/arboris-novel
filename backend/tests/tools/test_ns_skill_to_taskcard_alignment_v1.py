from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PYTHON = sys.executable
GENERATOR = REPO_ROOT / "scripts/tools/ns_skill_to_taskcard_generator_v1.py"


def _run(cmd: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        env=merged_env,
        text=True,
        capture_output=True,
        check=False,
    )


def _write_report(path: Path, payload: dict) -> Path:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def test_generator_blocks_direct_cli_without_token(tmp_path: Path) -> None:
    report = _write_report(
        tmp_path / "report.json",
        {
            "schema": "docker_truth_audit_v1",
            "status": "conflicted",
            "target": "ns.prompt_engine",
            "gaps": ["docker prompt root mismatch"],
            "recommendations": ["align docker prompt roots"],
            "evidence": ["deploy/docker-compose.yml"],
        },
    )
    result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(report),
            "--out-json",
            str(tmp_path / "taskcard.json"),
            "--out-md",
            str(tmp_path / "taskcard.md"),
        ]
    )
    assert result.returncode != 0
    assert "BLOCKED_BY_ORCHESTRATOR=1" in result.stdout


def test_generator_blocks_when_wave_not_ready(tmp_path: Path) -> None:
    report = _write_report(
        tmp_path / "report.json",
        {
            "schema": "pipeline_link_report_v1",
            "status": "partial",
            "target": "ns.data_ingest:novel_decomp",
            "gaps": ["missing_hop to api chain"],
            "recommendations": ["connect import route"],
            "evidence": ["backend/app/services/ingest/novel_decomp_engine.py"],
        },
    )
    result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(report),
            "--out-json",
            str(tmp_path / "taskcard.json"),
            "--out-md",
            str(tmp_path / "taskcard.md"),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": "NS-SKILL-TO-TASKCARD-001",
            "NS_ORCH_MODE": "next",
            "NS_ORCH_WAVE_STATUS": "LOCKED",
        },
    )
    assert result.returncode != 0
    assert "WAVE_GATE_BLOCKED=1" in result.stdout


def test_generator_outputs_contract_aligned_json_and_markdown(tmp_path: Path) -> None:
    report = _write_report(
        tmp_path / "report.json",
        {
            "schema": "docker_truth_audit_v1",
            "status": "conflicted",
            "target": "ns.prompt_engine",
            "gaps": ["docker prompt root mismatch", "missing hotcore in image"],
            "recommendations": ["align docker prompt roots", "mount hotcore"],
            "evidence": ["deploy/docker-compose.yml", "deploy/Dockerfile"],
        },
    )
    out_json = tmp_path / "taskcard.json"
    out_md = tmp_path / "taskcard.md"
    result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(report),
            "--out-json",
            str(out_json),
            "--out-md",
            str(out_md),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": "NS-SKILL-TO-TASKCARD-001",
            "NS_ORCH_MODE": "next",
            "NS_ORCH_WAVE_STATUS": "READY",
        },
    )
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["gap_type"] == "truth_drift"
    assert payload["priority"] == "P0"
    assert payload["dedupe_key"] == "ns.prompt_engine::truth_drift::ns.prompt_engine"
    assert payload["scope"] == payload["scope_lock"]
    assert payload["evidence"] == payload["evidence_refs"]
    markdown = out_md.read_text(encoding="utf-8")
    assert "A｜Goal" in markdown
    assert "B｜Workspace Policy" in markdown
    assert "C｜Scope Lock" in markdown
    assert "D｜Evidence Command Pack" in markdown
    assert "E｜Submission Pack" in markdown
    assert "dedupe_key: ns.prompt_engine::truth_drift::ns.prompt_engine" in markdown
    assert "Scope: deploy/docker-compose.yml, deploy/Dockerfile" in markdown
    assert "Evidence: deploy/docker-compose.yml, deploy/Dockerfile" in markdown


def test_generator_maps_pipeline_report_to_missing_link(tmp_path: Path) -> None:
    report = _write_report(
        tmp_path / "report.json",
        {
            "schema": "pipeline_link_report_v1",
            "status": "partial",
            "target": "ns.data_ingest:novel_decomp",
            "gaps": ["missing_hop to api chain"],
            "recommendations": ["connect import route"],
            "evidence": ["backend/app/services/ingest/novel_decomp_engine.py"],
        },
    )
    out_json = tmp_path / "taskcard.json"
    result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(report),
            "--out-json",
            str(out_json),
            "--out-md",
            str(tmp_path / "taskcard.md"),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": "NS-SKILL-TO-TASKCARD-001",
            "NS_ORCH_MODE": "next",
            "NS_ORCH_WAVE_STATUS": "READY",
        },
    )
    assert result.returncode == 0
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["gap_type"] == "missing_link"
    assert payload["priority"] == "P1"
    assert payload["dedupe_key"] == "ns.data_ingest::missing_link::ns.data_ingest:novel_decomp"


def test_generator_fails_closed_on_missing_required_fields(tmp_path: Path) -> None:
    report = _write_report(
        tmp_path / "report.json",
        {
            "schema": "docker_truth_audit_v1",
            "status": "conflicted",
            "target": "ns.prompt_engine",
            "gaps": ["docker prompt root mismatch"],
            "recommendations": ["align docker prompt roots"],
        },
    )
    result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(report),
            "--out-json",
            str(tmp_path / "taskcard.json"),
            "--out-md",
            str(tmp_path / "taskcard.md"),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": "NS-SKILL-TO-TASKCARD-001",
            "NS_ORCH_MODE": "next",
            "NS_ORCH_WAVE_STATUS": "READY",
        },
    )
    assert result.returncode != 0
    assert "TASKCARD_GENERATION_OK=false" in result.stdout
    assert "missing_required_fields:evidence" in result.stdout
