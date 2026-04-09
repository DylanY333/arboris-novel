#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


FORBIDDEN = [
    "unattended_automation",
    "multi_task_unattended_execution",
    "parallel_task_executors_on_same_queue",
    "generator_admission_into_real_queue",
]


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _dump_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_args() -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description="Evaluate controlled automation hardening readiness.")
    parser.add_argument("--preflight-json", default=str(repo_root / "docs/ssot/ns_automation_hardening_preflight_snapshot_v1.json"))
    parser.add_argument("--stability-json", default=str(repo_root / "docs/ssot/ns_automation_hardening_stability_snapshot_v1.json"))
    parser.add_argument("--runbook-md", default=str(repo_root / "docs/runbooks/maca_autoflow_ops_v1.md"))
    parser.add_argument("--entrypoint-path", default="/Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_entrypoint_v1.sh")
    parser.add_argument("--launchagent-plist", default="/Users/dylanyeh/Library/LaunchAgents/ai.codex.auto_exec_entrypoint_v1.plist")
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    return parser.parse_args()


def build_report(preflight: dict, stability: dict, runbook_text: str, entrypoint_path: Path, plist_path: Path) -> dict:
    checks = preflight.get("checks", {})
    stability_eval = stability.get("evaluation", {})
    blockers: list[str] = []

    entrypoint_exists = entrypoint_path.exists()
    plist_exists = plist_path.exists()
    runbook_has_single_entrypoint = str(entrypoint_path) in runbook_text and "Single Entrypoint" in runbook_text
    runbook_has_evidence_triplet = all(marker in runbook_text for marker in ("_proof.md", "_run.json", "_command.log"))

    if not entrypoint_exists or not plist_exists or not runbook_has_single_entrypoint or not runbook_has_evidence_triplet:
        blockers.append("single_entrypoint_missing")
    if not preflight.get("preflight_pass", False):
        blockers.append("preflight_red")
    if not checks.get("routing_gate", {}).get("routing_ok", False):
        blockers.append("routing_gate_red")
    if not checks.get("evidence_gate", {}).get("evidence_ok", False):
        blockers.append("evidence_gate_red")
    if not checks.get("host_boundary", {}).get("boundary_ok", False):
        blockers.append("host_boundary_red")

    governed_lane_allowed = not blockers
    cutover_ready = governed_lane_allowed and stability_eval.get("cutover_gate") == "PASS"
    automation_mode = "CONTROLLED_GOVERNED_LANE" if governed_lane_allowed else "HOLD"

    next_actions = []
    if governed_lane_allowed:
        next_actions.append("stay_single_entrypoint_only")
        next_actions.append("keep_one_execution_lane_plus_optional_review_and_test_lanes")
    else:
        next_actions.append("repair_preflight_or_single_entrypoint_contract")
    if not cutover_ready:
        next_actions.append("remain_governed_mode_until_stability_cutover_gate_passes")

    return {
        "schema": "ns_automation_hardening_gate_v1",
        "governed_lane_status": "ALLOW" if governed_lane_allowed else "BLOCKED",
        "automation_mode": automation_mode,
        "cutover_ready": cutover_ready,
        "unattended_automation_allowed": False,
        "single_entrypoint": {
            "entrypoint_path": str(entrypoint_path),
            "entrypoint_exists": entrypoint_exists,
            "launchagent_plist": str(plist_path),
            "launchagent_plist_exists": plist_exists,
            "runbook_has_single_entrypoint": runbook_has_single_entrypoint,
            "runbook_has_evidence_triplet": runbook_has_evidence_triplet,
        },
        "preflight": {
            "preflight_pass": bool(preflight.get("preflight_pass", False)),
            "routing_ok": bool(checks.get("routing_gate", {}).get("routing_ok", False)),
            "evidence_ok": bool(checks.get("evidence_gate", {}).get("evidence_ok", False)),
            "host_boundary_ok": bool(checks.get("host_boundary", {}).get("boundary_ok", False)),
        },
        "stability": {
            "result": stability_eval.get("result"),
            "reason": stability_eval.get("reason"),
            "cutover_gate": stability_eval.get("cutover_gate"),
            "earliest_possible_pass_utc": stability_eval.get("earliest_possible_pass_utc"),
        },
        "parallel_execution_policy": {
            "execution_lanes_allowed": 1,
            "review_lanes_allowed": 2,
            "single_entrypoint_required": True,
        },
        "forbidden": FORBIDDEN,
        "blockers": blockers,
        "next_actions": next_actions,
    }


def render_md(report: dict) -> str:
    blockers = "\n".join(f"- {item}" for item in report["blockers"]) or "- none"
    next_actions = "\n".join(f"- {item}" for item in report["next_actions"])
    forbidden = "\n".join(f"- {item}" for item in report["forbidden"])
    return "\n".join(
        [
            "# NS Automation Hardening Gate v1",
            "",
            f"- governed_lane_status: `{report['governed_lane_status']}`",
            f"- automation_mode: `{report['automation_mode']}`",
            f"- unattended automation: `{'ALLOW' if report['unattended_automation_allowed'] else 'BLOCKED'}`",
            f"- cutover_ready: `{report['cutover_ready']}`",
            "",
            "## Single Entrypoint",
            f"- entrypoint_path: `{report['single_entrypoint']['entrypoint_path']}`",
            f"- entrypoint_exists: `{report['single_entrypoint']['entrypoint_exists']}`",
            f"- launchagent_plist_exists: `{report['single_entrypoint']['launchagent_plist_exists']}`",
            f"- runbook_has_single_entrypoint: `{report['single_entrypoint']['runbook_has_single_entrypoint']}`",
            f"- runbook_has_evidence_triplet: `{report['single_entrypoint']['runbook_has_evidence_triplet']}`",
            "",
            "## Blockers",
            blockers,
            "",
            "## Next Actions",
            next_actions,
            "",
            "## Forbidden",
            forbidden,
        ]
    )


def main() -> int:
    args = parse_args()
    preflight = _load_json(Path(args.preflight_json))
    stability = _load_json(Path(args.stability_json))
    runbook_text = _read_text(Path(args.runbook_md))
    report = build_report(preflight, stability, runbook_text, Path(args.entrypoint_path), Path(args.launchagent_plist))
    _dump_json(Path(args.out_json), report)
    Path(args.out_md).write_text(render_md(report) + "\n", encoding="utf-8")
    print(f"AUTOMATION_MODE={report['automation_mode']}")
    print(f"GOVERNED_LANE_STATUS={report['governed_lane_status']}")
    print(f"UNATTENDED_AUTOMATION_ALLOWED={'1' if report['unattended_automation_allowed'] else '0'}")
    return 0 if report["governed_lane_status"] == "ALLOW" else 1


if __name__ == "__main__":
    sys.exit(main())
