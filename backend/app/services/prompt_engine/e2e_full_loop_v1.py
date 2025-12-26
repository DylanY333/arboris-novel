from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from typing import Any, Dict

from app.services.prompt_engine.e2e_render_snapshot_v1 import build_e2e_render_snapshot
from app.services.prompt_engine.prompt_orchestrator_hotcore_v1 import build_prompt_blocks


def _stable_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _payload_snapshot(payload_v3: dict) -> Dict[str, Any]:
    # Read-only snapshots of allowed contexts (deterministic empty defaults).
    template_context: Dict[str, Any] = deepcopy(payload_v3.get("template_context", {}) or {})
    orchestrator_context: Dict[str, Any] = deepcopy(payload_v3.get("orchestrator_context", {}) or {})
    evaluator_context: Dict[str, Any] = deepcopy(payload_v3.get("evaluator_context", {}) or {})
    return {
        "template_context": template_context,
        "orchestrator_context": orchestrator_context,
        "evaluator_context": evaluator_context,
    }


def _snapshot_sha256(snapshot: Dict[str, Any]) -> str:
    canonical = _stable_json(snapshot).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def run_full_loop(*, payload_v3: dict) -> dict:
    """
    Snapshot-only E2E full loop.
    - MUST NOT invoke LLM
    - MUST NOT perform external I/O
    - MUST be deterministic
    - MUST treat payload_v3 as read-only (no mutation, including nested dicts)
    """
    payload_snapshot = _payload_snapshot(payload_v3)
    rendered = build_e2e_render_snapshot(payload_v3=payload_snapshot)
    prompt_blocks_result = build_prompt_blocks(payload_v3=payload_snapshot)

    snapshot_base: Dict[str, Any] = {
        "task_id": "NS-PE-911-E2E-FullLoop-v1",
        "payload_v3": payload_snapshot,
        "rendered": rendered,
        "meta": {
            "prompt_blocks_result": prompt_blocks_result,
            "hotcore_orchestrator": "prompt_orchestrator_hotcore_v1",
        },
    }
    snapshot = dict(snapshot_base)
    snapshot["sha256"] = _snapshot_sha256(snapshot_base)
    return snapshot


def replay(snapshot: dict) -> dict:
    payload_v3 = deepcopy(snapshot.get("payload_v3", {}) or {})
    return run_full_loop(payload_v3=payload_v3)
