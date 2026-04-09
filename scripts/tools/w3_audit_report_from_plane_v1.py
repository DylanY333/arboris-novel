#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[2]
SSOT_PATH = ROOT / "docs" / "mswea" / "contracts" / "plane_pipeline_endpoints_ssot_v1.md"
OUT_DIR = ROOT / "artifacts" / "w3_audit"


def fail(reason: str) -> int:
    print(f"RESULT=FAIL reason={reason}")
    return 1


def read_ssot() -> Dict[str, Any]:
    text = SSOT_PATH.read_text(encoding="utf-8")
    match = re.search(r"```json\r?\n(.*?)\r?\n```", text, re.DOTALL)
    if not match:
        raise ValueError("missing_json_fence")
    data = json.loads(match.group(1))
    host = data.get("mac_b_ssh_host") or data.get("mac_b_host")
    user = data.get("mac_b_ssh_user") or data.get("mac_b_user")
    port = data.get("mac_b_ssh_port") or data.get("mac_b_port")
    if not host or not user or port is None:
        raise ValueError("missing_ssot_keys")
    data["mac_b_ssh_host"] = host
    data["mac_b_ssh_user"] = user
    data["mac_b_ssh_port"] = port
    if "mac_b_inbox_dir" not in data:
        raise ValueError("missing_key:mac_b_inbox_dir")
    return data


def latest_remote_audit_path(host: str, user: str, port: int) -> str:
    cmd = [
        "ssh",
        "-p",
        str(port),
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=10",
        "-o",
        "StrictHostKeyChecking=no",
        "-o",
        "UserKnownHostsFile=/dev/null",
        f"{user}@{host}",
        "bash",
        "-lc",
        "ls -t ~/plane_import/audit/w3_plane_audit.*.json 2>/dev/null | head -n 1",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        return ""
    return proc.stdout.strip()


def scp_remote_file(host: str, user: str, port: int, remote_path: str, dest: Path) -> bool:
    cmd = [
        "scp",
        "-P",
        str(port),
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=10",
        "-o",
        "StrictHostKeyChecking=no",
        "-o",
        "UserKnownHostsFile=/dev/null",
        f"{user}@{host}:{remote_path}",
        str(dest),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode == 0


def ssh_download_file(host: str, user: str, port: int, remote_path: str, dest: Path) -> bool:
    cmd = [
        "ssh",
        "-p",
        str(port),
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=10",
        "-o",
        "StrictHostKeyChecking=no",
        f"{user}@{host}",
        "bash",
        "-lc",
        f"cat '{remote_path}'",
    ]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0 or not proc.stdout:
        return False
    dest.write_bytes(proc.stdout)
    return True


def pick_fallback_host(primary: str) -> str:
    if primary == "100.113.180.76":
        return "100.96.20.87"
    return "100.113.180.76"


def latest_local_audit_path() -> str:
    if not OUT_DIR.is_dir():
        return ""
    latest = None
    for path in sorted(OUT_DIR.glob("w3_plane_audit.*.json")):
        if not latest or path.stat().st_mtime > latest.stat().st_mtime:
            latest = path
    return str(latest) if latest else ""


def load_audit(path: Path) -> List[Dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        if "items" in data and isinstance(data["items"], list):
            items = data["items"]
        else:
            items = [data]
    else:
        items = []
    return [item for item in items if isinstance(item, dict)]


def is_done_state(state: str) -> bool:
    lowered = re.sub(r"\s+", " ", state.strip().lower())
    normalized = lowered.replace("/", " / ")
    tokens = {token.strip() for token in normalized.split()}
    if lowered in {"done", "completed", "complete"}:
        return True
    if "done" in tokens and "sealed" in tokens:
        return True
    if lowered in {"sealed", "done (sealed)", "done / sealed", "done/sealed"}:
        return True
    if lowered.startswith("done") and "sealed" in lowered:
        return True
    return False


def normalize_state(state: str) -> str:
    if not state:
        return "OTHER"
    lowered = state.strip().lower()
    if is_done_state(state):
        return "DONE"
    if "blocked" in lowered:
        return "BLOCKED"
    if lowered == "spec ready":
        return "SPEC_READY"
    if lowered == "queued (factory)":
        return "QUEUED_FACTORY"
    return "OTHER"


def collect_fields(item: Dict[str, Any]) -> Dict[str, Any]:
    state_name = str(item.get("state_name") or item.get("state") or "")
    project_name = str(item.get("project_name") or item.get("project") or "unknown")
    task_id = str(item.get("task_id") or item.get("id") or item.get("task") or "unknown")
    wid = str(item.get("plane_wid") or item.get("wid") or item.get("uuid") or "")
    labels = item.get("labels") if isinstance(item.get("labels"), list) else []
    router_route = str(item.get("router_route") or item.get("route") or "")
    gates = item.get("gates") or item.get("gate_evidence")
    return {
        "state_name": state_name,
        "project_name": project_name,
        "task_id": task_id,
        "wid": wid,
        "labels": [str(label) for label in labels],
        "router_route": router_route,
        "gates": gates,
    }


def gap_categories(item: Dict[str, Any]) -> List[str]:
    gaps = []
    state_name = item["state_name"]
    lowered = state_name.lower()
    labels = item["labels"]
    router_route = item["router_route"]
    wid = item["wid"]

    if normalize_state(state_name) == "OTHER" or "idea" in lowered or "input" in lowered:
        gaps.append("State governance gap")
    if router_route and "spec" in router_route.lower():
        gaps.append("Route gap")
    if not labels or "allow:auto-code" not in labels:
        gaps.append("Auto-code gap")
    if not item.get("gates"):
        gaps.append("Gates gap")
    if not wid or not state_name:
        gaps.append("Writeback gap")
    return gaps


def write_report(items: List[Dict[str, Any]], report_path: Path) -> None:
    totals = Counter()
    by_project = Counter()
    by_state = Counter()
    unfinished: Dict[str, Dict[str, List[Dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    gap_map: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    done_states_matched = set()
    unfinished_states = set()

    for item in items:
        fields = collect_fields(item)
        state_name = fields["state_name"]
        project = fields["project_name"]
        norm_state = normalize_state(state_name)
        totals["TOTAL"] += 1
        totals[norm_state] += 1
        by_project[(project, norm_state)] += 1
        by_state[state_name] += 1
        if norm_state == "DONE":
            done_states_matched.add(state_name)
        else:
            unfinished_states.add(state_name)
            unfinished[state_name][project].append(fields)
            for gap in gap_categories(fields):
                gap_map[gap].append(fields)
    totals["UNFINISHED"] = totals["TOTAL"] - totals["DONE"]

    lines = []
    lines.append("# W3 Completion Report")
    lines.append("")
    lines.append("## Totals")
    lines.append(
        "- TOTAL={total} DONE={done} UNFINISHED={unfinished} BLOCKED={blocked} SPEC_READY={spec_ready} QUEUED_FACTORY={queued} OTHER={other}".format(
            total=totals["TOTAL"],
            done=totals["DONE"],
            unfinished=totals["UNFINISHED"],
            blocked=totals["BLOCKED"],
            spec_ready=totals["SPEC_READY"],
            queued=totals["QUEUED_FACTORY"],
            other=totals["OTHER"],
        )
    )
    lines.append(f"- DONE_STATES_MATCHED={sorted(done_states_matched)}")
    lines.append(f"- UNFINISHED_STATES={sorted(unfinished_states)}")
    lines.append("")
    lines.append("## Breakdown by Project")
    if by_project:
        for (project, state), count in sorted(by_project.items()):
            lines.append(f"- {project} / {state}: {count}")
    else:
        lines.append("- none")
    lines.append("")
    lines.append("## Breakdown by State")
    if by_state:
        for state, count in sorted(by_state.items()):
            lines.append(f"- {state}: {count}")
    else:
        lines.append("- none")
    lines.append("")
    lines.append("## Unfinished Tasks")
    if unfinished:
        for state in sorted(unfinished.keys()):
            lines.append(f"### {state}")
            for project in sorted(unfinished[state].keys()):
                lines.append(f"- {project}")
                for fields in unfinished[state][project]:
                    label_str = ",".join(fields["labels"]) if fields["labels"] else ""
                    lines.append(
                        f"  - task_id={fields['task_id']} wid={fields['wid']} labels=[{label_str}]"
                    )
    else:
        lines.append("- none")
    lines.append("")
    lines.append("## Gap Diagnosis")
    if gap_map:
        for gap, entries in sorted(gap_map.items()):
            lines.append(f"- {gap}: {len(entries)}")
            for fields in entries:
                lines.append(
                    f"  - task_id={fields['task_id']} state={fields['state_name']} project={fields['project_name']}"
                )
    else:
        lines.append("- none")
    lines.append("")
    lines.append("## Next Plan")
    plan = []
    if gap_map.get("State governance gap"):
        plan.append("Audit OTHER/Idea/Input tasks and move them to Spec Ready or close them.")
    if gap_map.get("Route gap"):
        plan.append("Route Spec-only tasks into L2B queue with explicit routing metadata.")
    if gap_map.get("Auto-code gap"):
        plan.append("Add allow:auto-code labels where safe to enable auto execution.")
    if gap_map.get("Gates gap"):
        plan.append("Capture gates evidence for blocked tasks before advancing.")
    if gap_map.get("Writeback gap"):
        plan.append("Repair missing wid/state mappings to unblock writeback.")
    if not plan:
        plan = ["Review backlog to identify the next batch of Spec Ready tasks."]
    for item in plan[:5]:
        lines.append(f"- {item}")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pull-latest", action="store_true", default=False)
    parser.add_argument("--local-audit", default="")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    audit_path = ""
    if args.local_audit:
        audit_path = args.local_audit
    else:
        try:
            ssot = read_ssot()
        except Exception as exc:
            return fail(f"ssot_read_failed:{exc}")
        try:
            port = int(ssot["mac_b_ssh_port"])
        except Exception:
            return fail("invalid_port")
        primary_host = ssot["mac_b_ssh_host"]
        fallback_host = pick_fallback_host(primary_host)
        ssh_primary_ok = False
        ssh_fallback_ok = False
        remote_path = latest_remote_audit_path(primary_host, ssot["mac_b_ssh_user"], port)
        if remote_path:
            ssh_primary_ok = True
            host_used = primary_host
        else:
            remote_path = latest_remote_audit_path(fallback_host, ssot["mac_b_ssh_user"], port)
            if remote_path:
                ssh_fallback_ok = True
                host_used = fallback_host
            else:
                host_used = primary_host
        print(f"SSH_PRIMARY_OK={'true' if ssh_primary_ok else 'false'}")
        print(f"SSH_FALLBACK_OK={'true' if ssh_fallback_ok else 'false'}")
        if not remote_path:
            local_path = latest_local_audit_path()
            if not local_path:
                print(f"SSH_HOST_USED={host_used}")
                return fail("ssh_failed")
            host_used = "local_cache"
            print(f"SSH_HOST_USED={host_used}")
            audit_path = local_path
        else:
            print(f"SSH_HOST_USED={host_used}")
            dest_path = OUT_DIR / Path(remote_path).name
            if not scp_remote_file(host_used, ssot["mac_b_ssh_user"], port, remote_path, dest_path):
                if not ssh_download_file(host_used, ssot["mac_b_ssh_user"], port, remote_path, dest_path):
                    return fail("scp_failed")
            audit_path = str(dest_path)

    audit_file = Path(audit_path)
    if not audit_file.is_file():
        return fail("audit_not_found")

    items = load_audit(audit_file)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report_path = OUT_DIR / f"w3_completion_report.{ts}.md"
    write_report(items, report_path)
    print(f"REPORT_PATH={report_path}")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
