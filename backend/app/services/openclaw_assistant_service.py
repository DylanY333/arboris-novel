from __future__ import annotations

from datetime import datetime
from hashlib import sha256
from typing import Any, Dict, List
from uuid import uuid4

from app.schemas.openclaw_assistant import (
    HookAction,
    MutationPlanRef,
    OpenClawAssistantRequest,
    OpenClawAssistantResponse,
    OpenClawMemoryRead,
    OpenClawToolCall,
    Rollbackability,
)
from app.services.prompt_engine.prompt_orchestrator_hotcore_v1 import build_prompt_blocks


INTENT_LABELS = {
    "research": "研究勘查",
    "outline": "大綱規劃",
    "draft": "正文草擬",
    "rewrite": "重寫修補",
    "hook_repair": "鉤子修補",
    "prompt_review": "提示詞審查",
}


class OpenClawAssistantService:
    """Governed assistant facade for WritingDesk.

    The service remains deterministic. It prepares governed plans, contracts,
    and evidence references without directly invoking external LLMs.
    """

    def build_response(self, payload: OpenClawAssistantRequest) -> OpenClawAssistantResponse:
        payload_v3 = self._normalized_payload_v3(payload)
        blocks_result = build_prompt_blocks(payload_v3=payload_v3)

        risk_flags: List[str] = []
        prompt_blocks: List[Dict[str, Any]] = []
        if blocks_result.get("ok"):
            prompt_blocks = list(blocks_result.get("blocks") or [])
        else:
            risk_flags.append(f"hotcore:{blocks_result.get('error', 'unknown')}")

        if payload.safety_mode == "execute_guarded":
            risk_flags.append("execute_guarded_requires_entrypoint_gate")
        if payload.intent == "prompt_review":
            risk_flags.append("prompt_review_requires_reviewer_verdict")
        if payload.intent == "hook_repair":
            risk_flags.append("hook_resolution_requires_followup_validation")

        tool_calls = self._tool_calls_for(payload)
        memory_reads = self._memory_reads_for(payload)
        hook_actions = self._hook_actions_for(payload)
        mutation_plan_ref = self._mutation_plan_for(payload)
        rollbackability = self._rollbackability_for(payload, mutation_plan_ref)
        assistant_plan = self._assistant_plan(
            payload=payload,
            has_blocks=bool(prompt_blocks),
            has_hook_actions=bool(hook_actions),
            has_memory_reads=bool(memory_reads),
        )

        evidence_id = f"oc-assist-{uuid4().hex[:12]}"
        evidence_ref = {
            "evidence_id": evidence_id,
            "safety_mode": payload.safety_mode,
            "intent": payload.intent,
            "intent_label_zh": INTENT_LABELS[payload.intent],
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "request_sha256": self._request_digest(payload),
        }

        return OpenClawAssistantResponse(
            intent=payload.intent,
            intent_label_zh=INTENT_LABELS[payload.intent],
            assistant_plan=assistant_plan,
            prompt_blocks=prompt_blocks,
            tool_calls=tool_calls,
            memory_reads=memory_reads,
            risk_flags=sorted(set(risk_flags)),
            hook_actions=hook_actions,
            mutation_plan_ref=mutation_plan_ref,
            rollbackability=rollbackability,
            evidence_ref=evidence_ref,
            safety_mode=payload.safety_mode,
        )

    def _normalized_payload_v3(self, payload: OpenClawAssistantRequest) -> Dict[str, Any]:
        base = dict(payload.payload_v3_ref or {})
        if "scene_type" not in base or not base.get("scene_type"):
            base["scene_type"] = "scene"
        base.setdefault(
            "meta",
            {
                "project_id": payload.project_id,
                "novel_id": payload.novel_id,
                "chapter_id": payload.chapter_id,
                "scene_id": payload.scene_id,
            },
        )
        return base

    def _tool_calls_for(self, payload: OpenClawAssistantRequest) -> List[OpenClawToolCall]:
        mode = "read_only" if payload.safety_mode == "snapshot_only" else "guarded"
        calls = [
            OpenClawToolCall(
                tool="prompt_orchestrator_hotcore_v1",
                mode=mode,
                reason=f"intent:{payload.intent}",
                args={"intent": payload.intent, "project_id": payload.project_id},
            )
        ]
        if payload.intent == "research":
            calls.append(
                OpenClawToolCall(
                    tool="intake_radar_v1",
                    mode="read_only",
                    reason="collect_source_context",
                    args={"project_id": payload.project_id},
                )
            )
        if payload.intent == "prompt_review":
            calls.append(
                OpenClawToolCall(
                    tool="prompt_governance_matrix_v2",
                    mode="guarded_review",
                    reason="prepare_governed_prompt_review",
                    args={"chapter_id": payload.chapter_id, "scene_id": payload.scene_id},
                )
            )
        if payload.intent == "hook_repair":
            calls.append(
                OpenClawToolCall(
                    tool="hook_chain_ledger_v2",
                    mode="read_write_guarded",
                    reason="query_or_repair_open_hooks",
                    args={"chapter_id": payload.chapter_id},
                )
            )
        return calls

    def _memory_reads_for(self, payload: OpenClawAssistantRequest) -> List[OpenClawMemoryRead]:
        reads = [
            OpenClawMemoryRead(
                scope="project_snapshot",
                ref=f"project:{payload.project_id}",
                reason="align_current_workspace_state",
            ),
            OpenClawMemoryRead(
                scope="prompt_verdict_ledger",
                ref=f"prompt-verdict:{payload.project_id}",
                reason="consume_latest_governed_prompt_decisions",
            ),
        ]
        if payload.chapter_id:
            reads.append(
                OpenClawMemoryRead(
                    scope="chapter_obligation",
                    ref=f"chapter:{payload.chapter_id}",
                    reason="align_chapter_pressure_and_outcome",
                )
            )
        if payload.scene_id:
            reads.append(
                OpenClawMemoryRead(
                    scope="scene_obligation",
                    ref=f"scene:{payload.scene_id}",
                    reason="align_scene_task_and_turning_point",
                )
            )
        if payload.intent == "research":
            reads.append(
                OpenClawMemoryRead(
                    scope="intake_radar",
                    ref=f"intake:{payload.project_id}",
                    reason="collect_hot_topic_and_oddity_context",
                )
            )
        if payload.intent == "prompt_review":
            reads.append(
                OpenClawMemoryRead(
                    scope="prompt_family_bundle",
                    ref=f"prompt-family:{payload.project_id}",
                    reason="compare_proposal_to_current_canonical_prompt",
                )
            )
        if payload.intent == "hook_repair":
            reads.append(
                OpenClawMemoryRead(
                    scope="hook_chain_ledger",
                    ref=f"hook-chain:{payload.chapter_id or payload.project_id}",
                    reason="repair_open_or_overdue_hooks",
                )
            )
        return reads

    def _hook_actions_for(self, payload: OpenClawAssistantRequest) -> List[HookAction]:
        actions: List[HookAction] = []
        if payload.intent == "hook_repair":
            actions.append(
                HookAction(
                    action="query_open_hooks",
                    detail={
                        "chapter_id": payload.chapter_id,
                        "strategy": "prioritize_overdue_then_nearest_expected_resolve",
                    },
                )
            )
            actions.append(
                HookAction(
                    action="propose_payoff_candidates",
                    detail={"max_candidates": 3},
                )
            )
        return actions

    def _mutation_plan_for(self, payload: OpenClawAssistantRequest) -> MutationPlanRef:
        requires_verdict = payload.intent == "prompt_review"
        if payload.safety_mode == "snapshot_only":
            mode = "read_only"
            writeback = "none"
        elif payload.intent == "prompt_review":
            mode = "execute_guarded"
            writeback = "proposal_only"
        else:
            mode = "execute_guarded"
            writeback = "guarded_mutation_proposal"
        return MutationPlanRef(
            plan_id=f"oc-mutation-{payload.project_id}-{payload.intent}",
            mode=mode,
            writeback=writeback,
            requires_reviewer_verdict=requires_verdict,
        )

    def _rollbackability_for(
        self,
        payload: OpenClawAssistantRequest,
        mutation_plan_ref: MutationPlanRef,
    ) -> Rollbackability:
        if mutation_plan_ref.writeback == "none":
            return Rollbackability(
                status="不適用",
                rollback_required=False,
                snapshot_ref=None,
            )
        return Rollbackability(
            status="可回滾",
            rollback_required=True,
            snapshot_ref=f"rollback:{payload.project_id}:{payload.intent}",
        )

    def _assistant_plan(
        self,
        payload: OpenClawAssistantRequest,
        has_blocks: bool,
        has_hook_actions: bool,
        has_memory_reads: bool,
    ) -> List[str]:
        steps = [
            f"validate_request:{payload.intent}",
            f"resolve_intent_label:{INTENT_LABELS[payload.intent]}",
            f"assemble_prompt_blocks:{'hotcore_v1' if has_blocks else 'degraded'}",
            f"memory_reads:{'available' if has_memory_reads else 'none'}",
            f"execute_mode:{payload.safety_mode}",
        ]
        if has_hook_actions:
            steps.append("hook_chain_repair_path")
        if payload.intent == "prompt_review":
            steps.append("emit_prompt_review_mutation_plan")
        steps.append("emit_evidence_ref")
        return steps

    def _request_digest(self, payload: OpenClawAssistantRequest) -> str:
        raw = {
            "project_id": payload.project_id,
            "novel_id": payload.novel_id,
            "chapter_id": payload.chapter_id,
            "scene_id": payload.scene_id,
            "intent": payload.intent,
            "safety_mode": payload.safety_mode,
            "constraints": payload.constraints,
            "payload_v3_ref": payload.payload_v3_ref,
        }
        return sha256(str(raw).encode("utf-8")).hexdigest()
