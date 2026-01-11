#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.tools.mswea_factory_seal_request_schema_v1 import validate_request
from scripts.tools.mswea_factory_seal_state_models_v1 import build_state, write_state


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _append_jsonl(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")


def _ensure_dirs(factory_root: Path) -> dict:
    base = factory_root / "decision_inbox"
    paths = {
        "requests": base / "seal_requests",
        "queue": base / "seal_queue",
        "done": base / "seal_done",
        "rejected": base / "seal_rejected",
        "state": base / "seal_state",
        "dashboards": factory_root / "dashboards",
        "audit": factory_root / "artifacts" / "audit",
        "approvals": factory_root / "dashboards" / "approvals",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _approval_status(approvals_dir: Path, request_id: str) -> Tuple[str, Optional[dict]]:
    direct = approvals_dir / f"{request_id}.json"
    candidates = []
    if direct.exists():
        candidates.append(direct)
    else:
        candidates.extend(sorted(approvals_dir.glob("*.json")))

    for path in candidates:
        payload = _load_json(path)
        if str(payload.get("approval_id", "")) == request_id or str(
            payload.get("request_id", "")
        ) == request_id or path.name == f"{request_id}.json":
            status = str(payload.get("status", "DEFERRED")).upper()
            approve = payload.get("approve")
            if isinstance(approve, bool):
                return ("APPROVED" if approve else "REJECTED"), payload
            if status in ("APPROVED", "APPROVE", "YES", "TRUE"):
                return "APPROVED", payload
            if status in ("REJECTED", "REJECT", "NO", "FALSE"):
                return "REJECTED", payload
            return "DEFERRED", payload
    return "MISSING", None


def _apply_window_status(factory_root: Path, git_station_root: str) -> str:
    plan_path = factory_root / "dashboards" / "apply_window_plan_v2.json"
    if not plan_path.exists():
        return "MISSING"
    payload = _load_json(plan_path)
    apply_window = str(payload.get("apply_window", "0"))
    status = str(payload.get("status", ""))
    stations = payload.get("stations_targeted", [])
    targeted = False
    if isinstance(stations, list):
        for entry in stations:
            if str(entry.get("git_station_root", "")) == git_station_root:
                targeted = True
                break
    if apply_window != "1":
        return "CLOSED"
    if not targeted:
        return "NOT_TARGETED"
    if status in ("READY", "RAN"):
        return "OPEN"
    return "CLOSED"


def _run_guards(guards: List[str], git_station_root: Path) -> List[str]:
    reasons: List[str] = []
    for guard in guards:
        guard_path = str(guard)
        if not Path(guard_path).exists():
            reasons.append(f"GUARD_MISSING:{guard}")
            continue
        result = subprocess.run(
            guard_path, cwd=git_station_root, shell=True, capture_output=True, text=True
        )
        if result.returncode != 0:
            reasons.append(f"GUARD_FAIL:{guard}")
    return reasons


def _write_dashboard(factory_root: Path, state_rows: List[dict]) -> None:
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "generated_at": _now_iso(),
        "total": len(state_rows),
        "counts": {
            "WAIT": sum(1 for row in state_rows if row["state"] == "WAIT"),
            "READY": sum(1 for row in state_rows if row["state"] == "READY"),
            "REJECT": sum(1 for row in state_rows if row["state"] == "REJECT"),
            "DONE": sum(1 for row in state_rows if row["state"] == "DONE"),
        },
    }
    json_path = dashboards_dir / "seal_gate_v1.json"
    json_path.write_text(
        json.dumps({"summary": summary, "states": state_rows}, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )

    md_lines = [
        "# Seal Gate v1",
        "",
        f"Generated: {summary['generated_at']}",
        "",
        "| state | count |",
        "| --- | --- |",
        f"| WAIT | {summary['counts']['WAIT']} |",
        f"| READY | {summary['counts']['READY']} |",
        f"| REJECT | {summary['counts']['REJECT']} |",
        f"| DONE | {summary['counts']['DONE']} |",
        "",
        "## Latest States",
    ]
    for row in state_rows:
        reasons = ", ".join(row.get("reasons", []))
        md_lines.append(f"- {row['request_id']}: {row['state']} ({reasons})")
    md_lines.append("")
    (dashboards_dir / "seal_gate_v1.md").write_text(
        "\n".join(md_lines), encoding="utf-8"
    )


def _process_request(path: Path, paths: dict) -> dict:
    payload = _load_json(path)
    ok, errors = validate_request(payload)
    request_id = str(payload.get("request_id", ""))
    timestamp = _now_iso()

    audit_path = paths["audit"] / "seal_gate_v1.jsonl"
    state_dir = paths["state"]

    def audit(state: str, reasons: List[str]) -> None:
        _append_jsonl(
            audit_path,
            {
                "timestamp": timestamp,
                "request_id": request_id,
                "state": state,
                "reasons": reasons,
            },
        )

    if not ok:
        reasons = ["SCHEMA_INVALID"] + errors
        payload_path = paths["rejected"] / f"{request_id or path.stem}.json"
        payload_path.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        path.unlink(missing_ok=True)
        state_payload = build_state(request_id or path.stem, "REJECT", reasons)
        write_state(state_dir, request_id or path.stem, state_payload)
        audit("REJECT", reasons)
        return state_payload

    done_path = paths["done"] / f"{request_id}.json"
    queue_path = paths["queue"] / f"{request_id}.json"
    if done_path.exists():
        path.unlink(missing_ok=True)
        state_payload = build_state(request_id, "DONE", ["ALREADY_DONE"])
        write_state(state_dir, request_id, state_payload)
        audit("DONE", ["ALREADY_DONE"])
        return state_payload
    if queue_path.exists():
        state_payload = build_state(request_id, "WAIT", ["ALREADY_QUEUED"], True)
        write_state(state_dir, request_id, state_payload)
        audit("WAIT", ["ALREADY_QUEUED"])
        return state_payload

    git_station_root_value = str(payload.get("git_station_root", ""))
    git_station_root = Path(git_station_root_value).expanduser().resolve()
    wait_reasons: List[str] = []
    reject_reasons: List[str] = []

    if not git_station_root.exists():
        wait_reasons.append("GIT_STATION_MISSING")
    else:
        guard_reasons = _run_guards(payload.get("guards", []), git_station_root)
        if guard_reasons:
            wait_reasons.extend(guard_reasons)

    window_status = _apply_window_status(paths["root"], str(git_station_root))
    if window_status != "OPEN":
        wait_reasons.append(f"APPLY_WINDOW_{window_status}")

    approval_status, _ = _approval_status(paths["approvals"], request_id)
    if approval_status == "MISSING":
        wait_reasons.append("APPROVAL_MISSING")
    elif approval_status == "DEFERRED":
        wait_reasons.append("APPROVAL_DEFERRED")
    elif approval_status == "REJECTED":
        reject_reasons.append("APPROVAL_REJECTED")

    if reject_reasons:
        payload_path = paths["rejected"] / f"{request_id}.json"
        payload_path.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        path.unlink(missing_ok=True)
        state_payload = build_state(request_id, "REJECT", reject_reasons)
        write_state(state_dir, request_id, state_payload)
        audit("REJECT", reject_reasons)
        return state_payload

    if wait_reasons:
        state_payload = build_state(request_id, "WAIT", wait_reasons, True)
        write_state(state_dir, request_id, state_payload)
        audit("WAIT", wait_reasons)
        return state_payload

    queue_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    path.unlink(missing_ok=True)
    state_payload = build_state(request_id, "READY", ["GATE_OK"])
    write_state(state_dir, request_id, state_payload)
    audit("READY", ["GATE_OK"])
    return state_payload


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory seal gate orchestrator v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    paths = _ensure_dirs(factory_root)
    paths["root"] = factory_root

    ready_files = sorted(paths["requests"].glob("*.ready.json"))
    states: List[dict] = []
    for path in ready_files:
        states.append(_process_request(path, paths))

    _write_dashboard(factory_root, states)

    counts = {
        "WAIT": sum(1 for row in states if row["state"] == "WAIT"),
        "READY": sum(1 for row in states if row["state"] == "READY"),
        "REJECT": sum(1 for row in states if row["state"] == "REJECT"),
        "DONE": sum(1 for row in states if row["state"] == "DONE"),
    }

    print("SEAL_GATE_VERSION=v1")
    print(f"SEAL_REQUESTS_FOUND={len(ready_files)}")
    print(f"SEAL_WAIT={counts['WAIT']}")
    print(f"SEAL_READY={counts['READY']}")
    print(f"SEAL_REJECT={counts['REJECT']}")
    print(f"SEAL_DONE={counts['DONE']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
