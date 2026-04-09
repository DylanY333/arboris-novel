from __future__ import annotations

import json
from copy import deepcopy
from typing import Any, Dict

from app.services.prompt_engine.snapshot_index_writer_v1 import record_snapshot


def _stable_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def build_e2e_render_snapshot(*, payload_v3: dict, record: bool = True) -> Dict[str, Any]:
    """
    Snapshot-only E2E renderer.
    - MUST NOT invoke LLM
    - MUST NOT perform external I/O (except snapshot index append per contract)
    - MUST be deterministic
    - MUST treat payload_v3 as read-only (no mutation, including nested dicts)
    """
    # Read-only snapshots of allowed contexts (deterministic empty defaults).
    template_context: Dict[str, Any] = deepcopy(payload_v3.get("template_context", {}) or {})
    orchestrator_context: Dict[str, Any] = deepcopy(payload_v3.get("orchestrator_context", {}) or {})
    evaluator_context: Dict[str, Any] = deepcopy(payload_v3.get("evaluator_context", {}) or {})

    # Deterministic render of final_prompt (fixed ordering).
    final_prompt = (
        "=== TEMPLATE_CONTEXT ===\n"
        + _stable_json(template_context)
        + "\n=== ORCHESTRATOR_CONTEXT ===\n"
        + _stable_json(orchestrator_context)
        + "\n=== EVALUATOR_CONTEXT (READ-ONLY) ===\n"
        + _stable_json(evaluator_context)
        + "\n"
    )

    snapshot: Dict[str, Any] = {
        "template_context": template_context,
        "orchestrator_context": orchestrator_context,
        "evaluator_context": evaluator_context,
    }

    if record:
        record_snapshot(
            snapshot_body={"final_prompt": final_prompt, "snapshot": snapshot},
            producer_task_id="NS-PE-911-E2E-FullLoop-v1",
        )

    return {"final_prompt": final_prompt, "snapshot": snapshot}
