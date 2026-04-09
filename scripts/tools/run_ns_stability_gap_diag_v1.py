#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
LOG_ROOT = Path("/Users/dylanyeh/plane_import/logs")
LAUNCH_AGENT_LABEL = "ai.codex.auto_exec_entrypoint_v1"
LAUNCH_AGENT_PLIST = Path("/Users/dylanyeh/Library/LaunchAgents/ai.codex.auto_exec_entrypoint_v1.plist")

STABILITY_REPORT = AUDIT_ROOT / "stability_window_report_v1.json"
TIMELINE_JSONL = AUDIT_ROOT / "stability_window_timeline_v1.jsonl"
HEARTBEAT_JSON = AUDIT_ROOT / "entrypoint_heartbeat_v1.json"
NEXT_GATE_JSON = AUDIT_ROOT / "entrypoint_next_task_gate_v1.json"
EVIDENCE_GATE_JSON = AUDIT_ROOT / "entrypoint_evidence_gate_v1.json"
RUNTIME_SNAPSHOT_JSON = AUDIT_ROOT / "stability_gap_runtime_snapshot_v1.json"

REPORT_JSON = AUDIT_ROOT / "stability_gap_diagnostic_report_v1.json"
REPORT_MD = AUDIT_ROOT / "stability_gap_diagnostic_report_v1.md"
FIX_PLAN_MD = AUDIT_ROOT / "stability_gap_fix_plan_v1.md"

ROOT_CAUSE_CATEGORIES = {
    "launchd_runtime_gap",
    "heartbeat_append_gap",
    "queue_poll_gap",
    "evidence_poll_gap",
    "unknown_needs_manual_followup",
}


@dataclass(frozen=True)
class Gap:
    start_utc: str
    end_utc: str
    gap_minutes: float
    previous_source_of_truth_hash: str | None
    next_source_of_truth_hash: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "from_utc": self.start_utc,
            "to_utc": self.end_utc,
            "gap_minutes": self.gap_minutes,
            "previous_source_of_truth_hash": self.previous_source_of_truth_hash,
            "next_source_of_truth_hash": self.next_source_of_truth_hash,
        }


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_utc(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def iso_from_epoch(epoch_seconds: float) -> str:
    return datetime.fromtimestamp(epoch_seconds, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_markdown(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def require_inputs() -> None:
    required = [
        STABILITY_REPORT,
        TIMELINE_JSONL,
        HEARTBEAT_JSON,
        NEXT_GATE_JSON,
        EVIDENCE_GATE_JSON,
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"missing_required_inputs:{missing}")


def load_timeline() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in TIMELINE_JSONL.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    if len(rows) < 2:
        raise SystemExit("timeline_too_short")
    return rows


def relevant_gaps(rows: list[dict[str, Any]], effective_window_start_utc: str, threshold_minutes: int | float) -> list[Gap]:
    effective_start = parse_utc(effective_window_start_utc)
    relevant: list[Gap] = []
    for previous, current in zip(rows, rows[1:]):
        start = parse_utc(previous["timestamp_utc"])
        end = parse_utc(current["timestamp_utc"])
        gap_minutes = round((end - start).total_seconds() / 60.0, 2)
        if gap_minutes > float(threshold_minutes) and end >= effective_start:
            relevant.append(
                Gap(
                    start_utc=previous["timestamp_utc"],
                    end_utc=current["timestamp_utc"],
                    gap_minutes=gap_minutes,
                    previous_source_of_truth_hash=previous.get("source_of_truth_hash"),
                    next_source_of_truth_hash=current.get("source_of_truth_hash"),
                )
            )
    return relevant


def local_launchd_snapshot() -> dict[str, Any]:
    list_proc = subprocess.run(["launchctl", "list"], capture_output=True, text=True, check=False)
    print_proc = subprocess.run(
        ["launchctl", "print", f"gui/{os.getuid()}/{LAUNCH_AGENT_LABEL}"],
        capture_output=True,
        text=True,
        check=False,
    )
    stdout_log = LOG_ROOT / "auto_exec_entrypoint_v1.stdout.log"
    stderr_log = LOG_ROOT / "auto_exec_entrypoint_v1.stderr.log"
    return {
        "schema": "stability_gap_runtime_snapshot_v1",
        "generated_at_utc": now_utc(),
        "host_role": "execution_host_local",
        "launchagent_label": LAUNCH_AGENT_LABEL,
        "launchagent_plist_path": str(LAUNCH_AGENT_PLIST),
        "launchagent_plist_present": LAUNCH_AGENT_PLIST.exists(),
        "launchctl_list_contains_label": LAUNCH_AGENT_LABEL in list_proc.stdout,
        "launchctl_list_returncode": list_proc.returncode,
        "launchctl_print_returncode": print_proc.returncode,
        "launchctl_print_excerpt": (print_proc.stdout + print_proc.stderr).strip()[:400],
        "stdout_log_path": str(stdout_log),
        "stdout_log_exists": stdout_log.exists(),
        "stdout_log_mtime_utc": iso_from_epoch(stdout_log.stat().st_mtime) if stdout_log.exists() else None,
        "stderr_log_path": str(stderr_log),
        "stderr_log_exists": stderr_log.exists(),
        "stderr_log_mtime_utc": iso_from_epoch(stderr_log.stat().st_mtime) if stderr_log.exists() else None,
    }


def load_runtime_snapshot() -> dict[str, Any]:
    if RUNTIME_SNAPSHOT_JSON.exists():
        return read_json(RUNTIME_SNAPSHOT_JSON)
    return local_launchd_snapshot()


def classify_root_cause(
    gaps: list[Gap],
    runtime_snapshot: dict[str, Any],
    heartbeat: dict[str, Any],
    next_gate: dict[str, Any],
    evidence_gate: dict[str, Any],
    latest_sample_utc: str,
) -> tuple[str, str, list[str]]:
    reasons: list[str] = []
    latest_sample = parse_utc(latest_sample_utc)
    stdout_log_mtime_utc = runtime_snapshot.get("stdout_log_mtime_utc")
    stdout_log_gap_minutes = None
    if stdout_log_mtime_utc:
        stdout_log_gap_minutes = round((latest_sample - parse_utc(stdout_log_mtime_utc)).total_seconds() / 60.0, 2)

    service_missing = not runtime_snapshot.get("launchctl_list_contains_label", False)
    plist_present = runtime_snapshot.get("launchagent_plist_present", False)
    if service_missing and plist_present:
        reasons.append("LaunchAgent plist exists but launchctl list does not show the service label.")
    if runtime_snapshot.get("launchctl_print_returncode", 0) != 0:
        reasons.append("launchctl print fails on the sampled runtime host, so the entrypoint service is not currently loaded.")
    if stdout_log_gap_minutes is not None and stdout_log_gap_minutes > max(gap.gap_minutes for gap in gaps):
        reasons.append("entrypoint stdout log stopped updating long before the current active-window gaps closed.")
    if heartbeat.get("drift_class") == "healthy" and next_gate.get("blocked") == [] and evidence_gate.get("fail_count") == 0:
        reasons.append("When samples do exist, heartbeat/queue/evidence are healthy, so queue starvation is not the primary fault.")

    if service_missing and plist_present and gaps:
        return "launchd_runtime_gap", "high", reasons
    if heartbeat.get("drift_class") != "healthy":
        reasons.append("Heartbeat drift is unhealthy when sampled.")
        return "heartbeat_append_gap", "medium", reasons
    if next_gate.get("blocked"):
        reasons.append("Next-task gate shows blocked items during sampled points.")
        return "queue_poll_gap", "medium", reasons
    if evidence_gate.get("fail_count", 0) > 0:
        reasons.append("Evidence gate failures are present during sampled points.")
        return "evidence_poll_gap", "medium", reasons
    reasons.append("No single runtime source proves the cadence break on its own.")
    return "unknown_needs_manual_followup", "low", reasons


def build_fix_plan(category: str) -> dict[str, Any]:
    if category == "launchd_runtime_gap":
        return {
            "remediation_id": "FIX-STAB-LAUNCHD-001",
            "summary": "Reload the LaunchAgent and prove the 5-minute cadence resumes before trusting the 48h window again.",
            "steps": [
                "launchctl bootout gui/$UID/ai.codex.auto_exec_entrypoint_v1 2>/dev/null || true",
                "launchctl bootstrap gui/$UID /Users/dylanyeh/Library/LaunchAgents/ai.codex.auto_exec_entrypoint_v1.plist",
                "launchctl kickstart -k gui/$UID/ai.codex.auto_exec_entrypoint_v1",
            ],
            "verification_commands": [
                "launchctl print gui/$UID/ai.codex.auto_exec_entrypoint_v1 | sed -n '1,80p'",
                "python3 /Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_stability_window_validator_v1.py --append-current --next-gate-file /Users/dylanyeh/plane_import/audit/v3/entrypoint_next_task_gate_v1.json --heartbeat-file /Users/dylanyeh/plane_import/audit/v3/entrypoint_heartbeat_v1.json --evidence-file /Users/dylanyeh/plane_import/audit/v3/entrypoint_evidence_gate_v1.json --out-json /Users/dylanyeh/plane_import/audit/v3/stability_window_report_v1.json --out-md /Users/dylanyeh/plane_import/audit/v3/stability_window_report_v1.md",
                "python3 - <<'PY'\nimport json\nfrom pathlib import Path\nfrom datetime import datetime\nrows=[json.loads(line) for line in Path('/Users/dylanyeh/plane_import/audit/v3/stability_window_timeline_v1.jsonl').read_text().splitlines() if line.strip()]\nfmt='%Y-%m-%dT%H:%M:%SZ'\na=datetime.strptime(rows[-2]['timestamp_utc'], fmt)\nb=datetime.strptime(rows[-1]['timestamp_utc'], fmt)\ngap=(b-a).total_seconds()/60\nprint({'latest_gap_minutes': round(gap, 2)})\nraise SystemExit(0 if gap <= 10 else 1)\nPY",
            ],
        }
    return {
        "remediation_id": "FIX-STAB-MANUAL-001",
        "summary": "Collect more runtime evidence before changing release automation.",
        "steps": [
            "Capture a fresh runtime snapshot on the orchestrator host.",
            "Re-run the diagnostic after at least two new timeline samples are appended.",
        ],
        "verification_commands": [
            "python3 /Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_stability_window_validator_v1.py --append-current --next-gate-file /Users/dylanyeh/plane_import/audit/v3/entrypoint_next_task_gate_v1.json --heartbeat-file /Users/dylanyeh/plane_import/audit/v3/entrypoint_heartbeat_v1.json --evidence-file /Users/dylanyeh/plane_import/audit/v3/entrypoint_evidence_gate_v1.json --out-json /Users/dylanyeh/plane_import/audit/v3/stability_window_report_v1.json --out-md /Users/dylanyeh/plane_import/audit/v3/stability_window_report_v1.md",
        ],
    }


def render_report_md(report: dict[str, Any]) -> str:
    lines = [
        "# Stability Gap Diagnostic Report v1",
        "",
        f"- status: `{report['status']}`",
        f"- release_guidance: `{report['release_guidance']}`",
        f"- root_cause_category: `{report['root_cause']['category']}`",
        f"- root_cause_confidence: `{report['root_cause']['confidence']}`",
        "",
        "## Active-Window Gaps (>120m)",
    ]
    for gap in report["active_window_gaps"]:
        lines.append(f"- `{gap['from_utc']} -> {gap['to_utc']}` = `{gap['gap_minutes']}` minutes")
    lines.extend(["", "## Root Cause Evidence"])
    for reason in report["root_cause"]["evidence"]:
        lines.append(f"- {reason}")
    return "\n".join(lines)


def render_fix_plan_md(report: dict[str, Any], fix_plan: dict[str, Any]) -> str:
    lines = [
        "# Stability Gap Fix Plan v1",
        "",
        f"- remediation_id: `{fix_plan['remediation_id']}`",
        f"- root_cause_category: `{report['root_cause']['category']}`",
        f"- release_guidance: `{report['release_guidance']}`",
        "",
        "## Summary",
        fix_plan["summary"],
        "",
        "## Steps",
    ]
    for index, step in enumerate(fix_plan["steps"], start=1):
        lines.append(f"{index}. {step}")
    lines.extend(["", "## Verification Commands"])
    for command in fix_plan["verification_commands"]:
        lines.append("```bash")
        lines.append(command)
        lines.append("```")
    return "\n".join(lines)


def main() -> int:
    require_inputs()
    stability = read_json(STABILITY_REPORT)
    heartbeat = read_json(HEARTBEAT_JSON)
    next_gate = read_json(NEXT_GATE_JSON)
    evidence_gate = read_json(EVIDENCE_GATE_JSON)
    runtime_snapshot = load_runtime_snapshot()
    timeline_rows = load_timeline()
    evaluation = stability["evaluation"]
    gaps = relevant_gaps(
        timeline_rows,
        effective_window_start_utc=evaluation["effective_window_start_utc"],
        threshold_minutes=evaluation["max_gap_minutes"],
    )
    if not gaps:
        raise SystemExit("no_relevant_gaps_found")

    largest_gap = max(gaps, key=lambda gap: gap.gap_minutes)
    category, confidence, reasons = classify_root_cause(
        gaps,
        runtime_snapshot,
        heartbeat,
        next_gate,
        evidence_gate,
        evaluation["latest_sample_utc"],
    )
    if category not in ROOT_CAUSE_CATEGORIES:
        raise SystemExit(f"invalid_root_cause_category:{category}")

    fix_plan = build_fix_plan(category)
    report = {
        "schema": "stability_gap_diagnostic_report_v1",
        "generated_at_utc": now_utc(),
        "status": "PASS",
        "release_guidance": "HOLD",
        "release_reason_codes": ["RH-STAB-001", "DG-GAP-001"],
        "stability_snapshot": {
            "generated_at_utc": stability["generated_at_utc"],
            "result": evaluation["result"],
            "reason": evaluation["reason"],
            "coverage_hours": evaluation["coverage_hours"],
            "effective_window_start_utc": evaluation["effective_window_start_utc"],
            "max_observed_gap_minutes": evaluation["max_observed_gap_minutes"],
        },
        "active_window_gap_threshold_minutes": evaluation["max_gap_minutes"],
        "active_window_gaps": [gap.to_dict() for gap in gaps],
        "largest_relevant_gap": largest_gap.to_dict(),
        "current_sample_surfaces": {
            "heartbeat_drift_class": heartbeat.get("drift_class"),
            "next_task": next_gate.get("next_task"),
            "blocked": next_gate.get("blocked", []),
            "evidence_fail_count": evidence_gate.get("fail_count"),
            "evidence_pass_rate": evidence_gate.get("pass_rate"),
        },
        "runtime_snapshot": runtime_snapshot,
        "root_cause": {
            "category": category,
            "confidence": confidence,
            "evidence": reasons,
        },
        "machine_checkable_remediation": fix_plan,
        "release_or_cutover_override": False,
    }
    write_json(REPORT_JSON, report)
    write_markdown(REPORT_MD, render_report_md(report))
    write_markdown(FIX_PLAN_MD, render_fix_plan_md(report, fix_plan))
    print(f"RESULT=PASS ns_stability_gap_diag_v1 category={category} report={REPORT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
