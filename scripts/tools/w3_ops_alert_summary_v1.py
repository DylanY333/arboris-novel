#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def now_ts():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def read_ssot(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    if not m:
        raise ValueError("missing_json_fence")
    return json.loads(m.group(1))


def latest_alert(mac_a_root: Path):
    alerts = list(mac_a_root.glob("**/alert.json"))
    if not alerts:
        return None
    alerts.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return alerts[0]


def ssh_run(host, user, port, cmd):
    base = [
        "ssh",
        "-o",
        "BatchMode=yes",
        "-o",
        "StrictHostKeyChecking=yes",
        "-o",
        "ConnectTimeout=8",
        "-p",
        str(port),
        f"{user}@{host}",
        cmd,
    ]
    return subprocess.run(base, capture_output=True, text=True)


def latest_remote_path(host, user, port, root):
    cmd = f"ls -t {root}/*/*.json 2>/dev/null | head -n 1"
    res = ssh_run(host, user, port, cmd)
    if res.returncode != 0:
        return None, res
    path = res.stdout.strip()
    return path if path else None, res


def fetch_remote_json(host, user, port, path):
    cmd = f"cat '{path}'"
    res = ssh_run(host, user, port, cmd)
    if res.returncode != 0:
        return None
    try:
        return json.loads(res.stdout)
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mac-a-root", default="artifacts/w3_alerts/mac_a")
    parser.add_argument("--summary-root", default="artifacts/w3_alerts/summary")
    parser.add_argument(
        "--ssot",
        default="docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md",
    )
    args = parser.parse_args()

    ts = now_ts()
    summary_root = Path(args.summary_root)
    summary_dir = summary_root / ts
    summary_dir.mkdir(parents=True, exist_ok=True)

    mac_a_root = Path(args.mac_a_root)
    mac_a_found = False
    mac_a_overall = "UNKNOWN"
    mac_a_reasons = []
    mac_a_latest_dir = ""

    latest = latest_alert(mac_a_root)
    if latest:
        mac_a_found = True
        mac_a_latest_dir = str(latest.parent)
        try:
            data = json.loads(latest.read_text(encoding="utf-8"))
            mac_a_overall = data.get("overall", "UNKNOWN")
            mac_a_reasons = data.get("reasons", []) or []
        except Exception:
            mac_a_overall = "UNKNOWN"
            mac_a_reasons = []

    ssot = read_ssot(Path(args.ssot))
    host = ssot.get("mac_b_ssh_host", "")
    user = ssot.get("mac_b_ssh_user", "")
    port = ssot.get("mac_b_ssh_port", 22)

    mac_b_ssh_ok = True
    mac_b_reports_found = False
    latest_failed_report = ""
    latest_processed_report = ""
    latest_failed_reason = ""
    latest_processed_reason = ""

    failed_path, res1 = latest_remote_path(
        host, user, port, "~/plane_import/failed_reports/drive_writeback"
    )
    if res1.returncode != 0:
        mac_b_ssh_ok = False
    if failed_path:
        mac_b_reports_found = True
        latest_failed_report = failed_path
        data = fetch_remote_json(host, user, port, failed_path)
        if isinstance(data, dict):
            latest_failed_reason = str(data.get("reason", ""))

    processed_path, res2 = latest_remote_path(
        host, user, port, "~/plane_import/processed_reports/drive_writeback"
    )
    if res2.returncode != 0:
        mac_b_ssh_ok = False
    if processed_path:
        mac_b_reports_found = True
        latest_processed_report = processed_path
        data = fetch_remote_json(host, user, port, processed_path)
        if isinstance(data, dict):
            latest_processed_reason = str(data.get("reason", ""))

    summary = {
        "ts_utc": ts,
        "mac_a": {
            "found": mac_a_found,
            "latest_alert_dir": mac_a_latest_dir,
            "overall": mac_a_overall,
            "reasons": mac_a_reasons,
        },
        "mac_b": {
            "ssh_ok": mac_b_ssh_ok,
            "reports_found": mac_b_reports_found,
            "latest_failed_report": latest_failed_report,
            "latest_processed_report": latest_processed_report,
            "latest_failed_reason": latest_failed_reason,
            "latest_processed_reason": latest_processed_reason,
        },
    }

    summary_path = summary_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    latest_path = summary_root / "latest.json"
    shutil.copyfile(summary_path, latest_path)

    print("SUMMARY_RUN=OK")
    print(f"SUMMARY_DIR={summary_dir}")
    print(f"MAC_A_FOUND={'true' if mac_a_found else 'false'}")
    print(f"MAC_B_SSH_OK={'true' if mac_b_ssh_ok else 'false'}")
    print(f"MAC_B_REPORTS_FOUND={'true' if mac_b_reports_found else 'false'}")
    print("RESULT=PASS")


if __name__ == "__main__":
    main()
