from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional


@dataclass(frozen=True)
class LedgerEvent:
    schema_version: str
    job_id: str
    task_id: str
    event_type: str
    result: str
    refs: list[str]
    ts_utc: Optional[str] = None
    notes: Optional[str] = None


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _normalize_refs(refs: Iterable[str]) -> list[str]:
    return [str(ref) for ref in refs]


def write_event(
    job_dir: str | Path,
    task_id: str,
    result: str,
    event_type: str,
    refs: Iterable[str],
    base_dir: str | Path | None = None,
    notes: str | None = None,
    ts_utc: str | None = None,
) -> Path:
    base = Path(base_dir) if base_dir else Path.cwd()
    ledger_path = base / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"
    _ensure_dir(ledger_path.parent)

    job_path = Path(job_dir)
    job_id = job_path.name

    event = LedgerEvent(
        schema_version="ledger_event_v1",
        job_id=job_id,
        task_id=task_id,
        event_type=event_type,
        result=result,
        refs=_normalize_refs(refs),
        ts_utc=ts_utc or _now_iso(),
        notes=notes,
    )

    payload = {
        "schema_version": event.schema_version,
        "job_id": event.job_id,
        "task_id": event.task_id,
        "event_type": event.event_type,
        "result": event.result,
        "refs": event.refs,
        "ts_utc": event.ts_utc,
    }
    if event.notes:
        payload["notes"] = event.notes

    with ledger_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")

    return ledger_path
