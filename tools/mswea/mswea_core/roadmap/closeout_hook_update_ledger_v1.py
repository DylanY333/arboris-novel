from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from tools.mswea.mswea_core.roadmap.snapshot_builder_v1 import build_snapshot
from tools.mswea.mswea_core.roadmap.task_ledger_v1 import write_event


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def update_roadmap_after_closeout(
    job_dir: str | Path,
    base_dir: str | Path | None = None,
) -> None:
    job_path = Path(job_dir)
    closeout_path = job_path / "closeout" / "closeout.json"
    if not closeout_path.is_file():
        raise ValueError("closeout.json missing")

    closeout = _read_json(closeout_path)
    task_id = str(closeout.get("task_id", ""))
    result = str(closeout.get("result", "FAIL"))

    base = Path(base_dir) if base_dir else None
    if base:
        ref_path = str(job_path.relative_to(base) / "closeout" / "closeout.json")
    else:
        ref_path = str(closeout_path)

    write_event(
        job_dir=job_path,
        task_id=task_id,
        result=result,
        event_type="CLOSEOUT_WRITTEN",
        refs=[ref_path],
        base_dir=base_dir,
    )

    build_snapshot(base_dir=base_dir)
