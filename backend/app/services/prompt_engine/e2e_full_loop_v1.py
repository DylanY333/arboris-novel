from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from typing import Any, Dict

from app.services.prompt_engine.e2e_render_snapshot_v1 import build_e2e_render_snapshot
from app.services.prompt_engine.prompt_orchestrator_hotcore_v1 import build_prompt_blocks
from app.services.prompt_engine.snapshot_index_writer_v1 import record_snapshot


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
    evaluator_context = payload_snapshot.get("evaluator_context") or {}
    if not evaluator_context:
        raise RuntimeError("producer_missing_evaluation_surface")

    rendered_base = build_e2e_render_snapshot(payload_v3=payload_snapshot, record=False)
    prompt_blocks_result = build_prompt_blocks(payload_v3=payload_snapshot)
    rendered = {
        **rendered_base,
        "generation_result": {"final_prompt": rendered_base["final_prompt"]},
        "evaluation_preview": deepcopy(evaluator_context),
    }

    snapshot_base: Dict[str, Any] = {
        "task_id": "NS-PE-911-E2E-FullLoop-v1",
        "payload_v3": payload_snapshot,
        "rendered": rendered,
        "meta": {
            "prompt_blocks_result": prompt_blocks_result,
            "hotcore_orchestrator": "prompt_orchestrator_hotcore_v1",
            "evaluation_source": "payload_v3.evaluator_context",
            "evaluation_hash": _snapshot_sha256(rendered["evaluation_preview"]),
        },
    }
    record = record_snapshot(
        snapshot_body=snapshot_base,
        producer_task_id="NS-PE-911-E2E-FullLoop-v1",
    )
    snapshot = dict(snapshot_base)
    snapshot["snapshot_id"] = record["snapshot_id"]
    snapshot["snapshot_sha256"] = record["snapshot_sha256"]
    snapshot["sha256"] = record["snapshot_sha256"]
    snapshot["meta"]["snapshot_created_at"] = record["created_at"]
    snapshot["next_gen_seed"] = {
        "enabled": False,
        "source": "evaluation_preview",
        "revision_ref": None,
        "intent": None,
        "seed_payload_ref": None,
    }
    return snapshot


def replay(snapshot: dict) -> dict:
    payload_v3 = deepcopy(snapshot.get("payload_v3", {}) or {})
    return run_full_loop(payload_v3=payload_v3)
