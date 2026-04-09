from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PYTHON = sys.executable
GATE = REPO_ROOT / "scripts/tools/ns_automation_hardening_gate_v1.py"


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        env=os.environ.copy(),
        text=True,
        capture_output=True,
        check=False,
    )


def _write_json(path: Path, payload: dict) -> Path:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def test_gate_allows_controlled_governed_lane_but_blocks_unattended(tmp_path: Path) -> None:
    preflight = _write_json(
        tmp_path / "preflight.json",
        {
            "schema": "auto_exec_preflight_report_v1",
            "preflight_pass": True,
            "checks": {
                "routing_gate": {"routing_ok": True},
                "evidence_gate": {"evidence_ok": True},
                "host_boundary": {"boundary_ok": True},
                "stability_window": {"cutover_gate": "FAIL", "reason": "sample_gap_too_large"},
            },
        },
    )
    stability = _write_json(
        tmp_path / "stability.json",
        {
            "schema": "stability_window_report_v1",
            "evaluation": {
                "result": "FAIL",
                "reason": "sample_gap_too_large",
                "cutover_gate": "FAIL",
                "earliest_possible_pass_utc": "2026-03-19T13:11:46Z",
            },
        },
    )
    entrypoint = tmp_path / "entrypoint.sh"
    entrypoint.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    entrypoint.chmod(0o755)
    runbook = tmp_path / "runbook.md"
    runbook.write_text(
        f"# macA Autoflow Ops v1\n\n## Single Entrypoint\n- {entrypoint}\n\n## Evidence triplet\n- _proof.md\n- _run.json\n- _command.log\n",
        encoding="utf-8",
    )
    plist = tmp_path / "entrypoint.plist"
    plist.write_text("<plist/>", encoding="utf-8")
    out_json = tmp_path / "gate.json"
    out_md = tmp_path / "gate.md"

    result = _run(
        [
            PYTHON,
            str(GATE),
            "--preflight-json",
            str(preflight),
            "--stability-json",
            str(stability),
            "--runbook-md",
            str(runbook),
            "--entrypoint-path",
            str(entrypoint),
            "--launchagent-plist",
            str(plist),
            "--out-json",
            str(out_json),
            "--out-md",
            str(out_md),
        ]
    )
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["governed_lane_status"] == "ALLOW"
    assert payload["automation_mode"] == "CONTROLLED_GOVERNED_LANE"
    assert payload["unattended_automation_allowed"] is False
    assert payload["single_entrypoint"]["entrypoint_exists"] is True
    assert payload["single_entrypoint"]["runbook_has_single_entrypoint"] is True
    assert payload["parallel_execution_policy"]["execution_lanes_allowed"] == 1
    markdown = out_md.read_text(encoding="utf-8")
    assert "CONTROLLED_GOVERNED_LANE" in markdown
    assert "unattended automation: `BLOCKED`" in markdown


def test_gate_blocks_governed_execution_when_preflight_is_red(tmp_path: Path) -> None:
    preflight = _write_json(
        tmp_path / "preflight.json",
        {
            "schema": "auto_exec_preflight_report_v1",
            "preflight_pass": False,
            "checks": {
                "routing_gate": {"routing_ok": False},
                "evidence_gate": {"evidence_ok": True},
                "host_boundary": {"boundary_ok": True},
                "stability_window": {"cutover_gate": "FAIL", "reason": "sample_gap_too_large"},
            },
        },
    )
    stability = _write_json(
        tmp_path / "stability.json",
        {
            "schema": "stability_window_report_v1",
            "evaluation": {"result": "FAIL", "reason": "sample_gap_too_large", "cutover_gate": "FAIL"},
        },
    )
    entrypoint = tmp_path / "entrypoint.sh"
    entrypoint.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    entrypoint.chmod(0o755)
    runbook = tmp_path / "runbook.md"
    runbook.write_text(
        f"# macA Autoflow Ops v1\n\n## Single Entrypoint\n- {entrypoint}\n\n## Evidence triplet\n- _proof.md\n- _run.json\n- _command.log\n",
        encoding="utf-8",
    )
    plist = tmp_path / "entrypoint.plist"
    plist.write_text("<plist/>", encoding="utf-8")

    result = _run(
        [
            PYTHON,
            str(GATE),
            "--preflight-json",
            str(preflight),
            "--stability-json",
            str(stability),
            "--runbook-md",
            str(runbook),
            "--entrypoint-path",
            str(entrypoint),
            "--launchagent-plist",
            str(plist),
            "--out-json",
            str(tmp_path / "gate.json"),
            "--out-md",
            str(tmp_path / "gate.md"),
        ]
    )
    assert result.returncode != 0
    payload = json.loads((tmp_path / "gate.json").read_text(encoding="utf-8"))
    assert payload["governed_lane_status"] == "BLOCKED"
    assert payload["automation_mode"] == "HOLD"
    assert "preflight_red" in payload["blockers"]


def test_gate_fails_closed_when_single_entrypoint_assets_are_missing(tmp_path: Path) -> None:
    preflight = _write_json(
        tmp_path / "preflight.json",
        {
            "schema": "auto_exec_preflight_report_v1",
            "preflight_pass": True,
            "checks": {
                "routing_gate": {"routing_ok": True},
                "evidence_gate": {"evidence_ok": True},
                "host_boundary": {"boundary_ok": True},
                "stability_window": {"cutover_gate": "FAIL", "reason": "sample_gap_too_large"},
            },
        },
    )
    stability = _write_json(
        tmp_path / "stability.json",
        {
            "schema": "stability_window_report_v1",
            "evaluation": {"result": "FAIL", "reason": "sample_gap_too_large", "cutover_gate": "FAIL"},
        },
    )
    runbook = tmp_path / "runbook.md"
    runbook.write_text("# macA Autoflow Ops v1\n\n## Single Entrypoint\n- /tmp/missing-entrypoint.sh\n", encoding="utf-8")
    result = _run(
        [
            PYTHON,
            str(GATE),
            "--preflight-json",
            str(preflight),
            "--stability-json",
            str(stability),
            "--runbook-md",
            str(runbook),
            "--entrypoint-path",
            str(tmp_path / "missing-entrypoint.sh"),
            "--launchagent-plist",
            str(tmp_path / "missing.plist"),
            "--out-json",
            str(tmp_path / "gate.json"),
            "--out-md",
            str(tmp_path / "gate.md"),
        ]
    )
    assert result.returncode != 0
    payload = json.loads((tmp_path / "gate.json").read_text(encoding="utf-8"))
    assert payload["governed_lane_status"] == "BLOCKED"
    assert "single_entrypoint_missing" in payload["blockers"]
