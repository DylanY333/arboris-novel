from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional

from app.schemas.story_engine import StoryEnginePayloadV3
from app.services.rag.material_grouping_service import CANONICAL_GROUP_ORDER

PromptBlock = Dict[str, Any]


class PromptOrchestrator:
    """
    Consume-only prompt assembler for StoryEngine payload_v3.
    Best-effort: missing data simply omits blocks; never mutates inputs.
    """

    _OUTLINE_SLOTS = ("template_context", "pattern_feature_context", "toon_scene_structure")
    _SCENE_DRAFT_SLOTS = ("template_context", "pattern_feature_context", "toon_scene_structure")
    _REVISION_SLOTS = ("template_context", "evaluator_context")
    _EVALUATOR_SLOTS = ("template_context", "evaluator_context")
    _DECISION_TRACE_KEY = "decision_trace"

    def build_prompts(
        self, payload_v3: Optional[StoryEnginePayloadV3], *, material_groups: Optional[Mapping[str, Any]] = None
    ) -> List[PromptBlock]:
        if payload_v3 is None:
            return []

        groups = material_groups or {}
        blocks: List[PromptBlock] = []

        outline_slots = self._collect_slots(payload_v3, self._OUTLINE_SLOTS, groups, include_materials=True)
        if outline_slots:
            blocks.append(self._block("outline", outline_slots))

        scene_slots = self._collect_slots(payload_v3, self._SCENE_DRAFT_SLOTS, groups, include_materials=True)
        if scene_slots:
            blocks.append(self._block("scene_draft", scene_slots))

        revision_slots = self._collect_slots(payload_v3, self._REVISION_SLOTS, groups, include_materials=True)
        if revision_slots:
            blocks.append(self._block("revision", revision_slots))

        evaluator_slots = self._collect_slots(payload_v3, self._EVALUATOR_SLOTS, groups, include_materials=False)
        if evaluator_slots:
            blocks.append(self._block("evaluator", evaluator_slots))

        debug_block = self._build_debug_block(payload_v3)
        if debug_block:
            blocks.append(debug_block)

        return blocks

    def _collect_slots(
        self,
        payload_v3: StoryEnginePayloadV3,
        slot_keys: tuple[str, ...],
        material_groups: Mapping[str, Any],
        *,
        include_materials: bool,
    ) -> Dict[str, Any]:
        slots: Dict[str, Any] = {}
        for key in slot_keys:
            value = getattr(payload_v3, key, None)
            if self._is_present(value):
                slots[key] = value

        if include_materials:
            for group_key in CANONICAL_GROUP_ORDER:
                if group_key in slots:
                    continue
                value = material_groups.get(group_key) if isinstance(material_groups, Mapping) else None
                if self._is_present(value):
                    slots[group_key] = value

        return slots

    def _build_debug_block(self, payload_v3: StoryEnginePayloadV3) -> Optional[PromptBlock]:
        trace = None
        orchestrator_ctx = getattr(payload_v3, "orchestrator_context", None)
        if orchestrator_ctx is not None:
            trace = getattr(orchestrator_ctx, self._DECISION_TRACE_KEY, None)

        if not self._is_present(trace):
            return None

        return self._block("debug", {self._DECISION_TRACE_KEY: trace})

    def _block(self, family: str, slots: Dict[str, Any]) -> PromptBlock:
        return {"prompt_family": family, "slots": slots}

    def _is_present(self, value: Any) -> bool:
        if value is None:
            return False
        if isinstance(value, (list, tuple, dict)) and len(value) == 0:
            return False
        return True


__all__ = ["PromptOrchestrator", "PromptBlock"]
