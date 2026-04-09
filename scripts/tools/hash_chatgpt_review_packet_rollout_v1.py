#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from dual_track_followup_v1_common import read_json, sha256_path, write_json, write_markdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--packet-json", required=True)
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    return parser.parse_args()


def render_md(report: dict) -> str:
    lines = [
        "# ChatGPT Review Packet Rollout Hashes v1",
        "",
        f"- packet_json: `{report['packet_json']}`",
        f"- packet_md: `{report['packet_md']}`",
        "",
        "## Artifact Hashes",
    ]
    for row in report["hashes"]:
        lines.append(f"- `{row['label']}` -> `{row['path']}` sha256=`{row['sha256']}`")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    packet_json = Path(args.packet_json)
    packet_md = packet_json.with_suffix(".md")
    packet = read_json(packet_json)

    hashes = [
        {"label": "packet_json", "path": str(packet_json), "sha256": sha256_path(packet_json)},
        {"label": "packet_md", "path": str(packet_md), "sha256": sha256_path(packet_md)},
    ]
    for row in packet.get("artifact_index", []):
        path = Path(row["path"])
        hashes.append({"label": row["label"], "path": row["path"], "sha256": sha256_path(path)})

    report = {
        "schema": "chatgpt_review_packet_rollout_v1_hashes",
        "packet_json": str(packet_json),
        "packet_md": str(packet_md),
        "hashes": hashes,
    }
    write_json(Path(args.out_json), report)
    write_markdown(Path(args.out_md), render_md(report))
    print(f"RESULT=PASS chatgpt_review_packet_rollout_v1_hashes report={args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
