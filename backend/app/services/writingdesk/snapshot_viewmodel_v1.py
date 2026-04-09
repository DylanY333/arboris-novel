from __future__ import annotations

from typing import Any, Dict, List, Mapping

from app.services.writingdesk.consume_snapshot_api_v1 import get_consumed_snapshot


def _normalize_checklist_items(items: Any) -> List[str]:
    if not isinstance(items, list):
        return []
    return [str(item).strip() for item in items if str(item).strip()]


def _derive_revision_lists(evaluation_preview: Any) -> tuple[List[str], List[str]]:
    if not isinstance(evaluation_preview, Mapping):
        return [], []
    suggestions = _normalize_checklist_items(
        evaluation_preview.get("revision_checklist") or evaluation_preview.get("revision_suggestions")
    )
    hints = _normalize_checklist_items(evaluation_preview.get("evaluator_hints"))
    return suggestions, hints


def _build_revision_checklist(snapshot_id: str, evaluation_hash: str, suggestions: List[str], hints: List[str]) -> str:
    suggestion_lines = [f"- [ ] {item}" for item in suggestions] or ["- [ ] N/A"]
    hint_lines = [f"- [ ] {item}" for item in hints] or ["- [ ] N/A"]
    return "\n".join(
        [
            "# Revision Checklist",
            f"snapshot_id: {snapshot_id or 'N/A'}",
            f"revision_meta.snapshot_id: {snapshot_id or 'N/A'}",
            f"revision_meta.evaluation_hash: {evaluation_hash or 'N/A'}",
            "revision_meta.next_gen_candidate: false",
            "---",
            "## Suggestions",
            *suggestion_lines,
            "---",
            "## Evaluator Hints",
            *hint_lines,
        ]
    )


def _build_revision_prompt(snapshot_id: str, evaluation_hash: str, suggestions: List[str], hints: List[str]) -> str:
    checklist_lines = [f"- {item}" for item in [*suggestions, *hints]] or ["- N/A"]
    return "\n".join(
        [
            "# Revision Prompt",
            f"snapshot_id: {snapshot_id or 'N/A'}",
            f"revision_meta.snapshot_id: {snapshot_id or 'N/A'}",
            f"revision_meta.evaluation_hash: {evaluation_hash or 'N/A'}",
            "revision_meta.next_gen_candidate: false",
            "---",
            "You are an editor. Rewrite the draft to address the checklist below.",
            "Constraints: keep meaning, improve clarity, do not add new plot points.",
            "Checklist:",
            *checklist_lines,
        ]
    )


def _build_publish_revision_bundle(snapshot_id: str, generation_result: Any, revision_prompt: str) -> str:
    return "\n".join(
        [
            "# Bundle",
            "---",
            "## Publish Draft",
            f"snapshot_id: {snapshot_id or 'N/A'}",
            str(generation_result),
            "---",
            "## Revision Prompt",
            revision_prompt,
        ]
    )


def build_snapshot_viewmodel(*, snapshot: dict) -> dict:
    """
    Pure deterministic viewmodel builder.
    - No business logic
    - Read-only
    - UI-ready stable shape
    """
    consumed: Dict[str, Any] = get_consumed_snapshot(snapshot=snapshot)

    if not consumed.get("ok", False):
        # Wrap error as-is (no translation, no throw)
        return {"ok": False, "error": dict(consumed)}

    evaluation_preview = consumed["evaluation_preview"]
    suggestions, hints = _derive_revision_lists(evaluation_preview)
    snapshot_id = consumed["snapshot_id"]
    evaluation_hash = str((snapshot.get("meta") or {}).get("evaluation_hash") or "")
    revision_prompt = _build_revision_prompt(snapshot_id, evaluation_hash, suggestions, hints)

    return {
        "ok": True,
        "header": {
            "snapshot_id": consumed["snapshot_id"],
            "snapshot_sha256": consumed["snapshot_sha256"],
        },
        "content": {"generation_result": consumed["generation_result"]},
        "evaluation": {"preview": consumed["evaluation_preview"]},
        "revision": {
            "primary_sink": "revision_checklist",
            "checklist": [*suggestions, *hints],
            "prompt": revision_prompt,
            "publish_revision_bundle": _build_publish_revision_bundle(
                snapshot_id,
                consumed["generation_result"],
                revision_prompt,
            ),
            "meta": {
                "snapshot_id": snapshot_id,
                "evaluation_hash": evaluation_hash,
                "next_gen_candidate": False,
            },
        },
        "next_gen_seed": {
            "present": isinstance(snapshot.get("next_gen_seed"), Mapping),
            "enabled": bool((snapshot.get("next_gen_seed") or {}).get("enabled")),
            "consumed": False,
        },
    }
