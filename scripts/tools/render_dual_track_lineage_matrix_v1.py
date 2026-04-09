#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from dual_track_followup_v1_common import read_json, write_markdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lineage-root", required=True)
    parser.add_argument("--out-md", required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    lineage_root = Path(args.lineage_root)
    manifest = read_json(lineage_root / "dual_track_lineage_bindings_v1.json")

    lines = [
        "# Dual-Track Lineage Matrix v1",
        "",
        "| artifact_kind | artifact_family_id | release_candidate_ref | artifact_path |",
        "| --- | --- | --- | --- |",
    ]
    for row in manifest["bindings"]:
        lines.append(
            f"| `{row['artifact_kind']}` | `{row['artifact_family_id']}` | `{row['release_candidate_ref'] or '<none>'}` | `{row['artifact_path']}` |"
        )
    write_markdown(Path(args.out_md), "\n".join(lines))
    print(f"RESULT=PASS dual_track_lineage_matrix out_md={args.out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

