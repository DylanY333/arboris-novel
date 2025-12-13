from __future__ import annotations

from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence

from ...schemas.rag_author import (
    AuthorRagHit,
    AuthorRagPatternGroup,
    IntentSignals,
    OrchestratorV3Candidate,
)
from ...schemas.template_ranking import TemplateRankingResult

DecisionTrace = Dict[str, Any]


class OrchestratorDecisionTraceBuilder:
    """
    Deterministic trace builder for Orchestrator decision layer (NS-RAG-019).
    Produces explain-only decision trace without mutating orchestration outcomes.
    """

    TRACE_VERSION = "v1"
    DECISION_LAYER = "orchestrator"
    REASON_PRIORITY = [
        "relevance_high",
        "conflict_fit",
        "beat_coverage",
        "world_consistency",
        "character_alignment",
        "redundancy",
        "low_confidence",
        "policy_block",
    ]
    MATERIAL_GROUP_KEYS = ["template_context", "character_context", "worldbook_context", "prior_events", "constraints"]

    def __init__(self, clock: Optional[Callable[[], Any]] = None) -> None:
        self._clock = clock or (lambda: None)

    def build_trace(
        self,
        *,
        project_id: Optional[str],
        novel_id: Optional[str],
        scene_type: Optional[str],
        iteration_id: str,
        candidates: Sequence[OrchestratorV3Candidate],
        max_results: Optional[int],
        ranking: Mapping[str, TemplateRankingResult],
        intent: Optional[IntentSignals],
        rag_hits: Sequence[AuthorRagHit],
        material_groups: Sequence[AuthorRagPatternGroup],
        ranking_trace_ref: Optional[str] = None,
        request_id: Optional[str] = None,
        orchestrator_version: str = "v3",
    ) -> DecisionTrace:
        ranking_trace_ref = ranking_trace_ref or self._resolve_ranking_trace_ref(ranking)
        trace_id = self._build_trace_id(
            project_id=project_id,
            novel_id=novel_id,
            scene_type=scene_type,
            iteration_id=iteration_id,
            orchestrator_version=orchestrator_version,
            request_id=request_id,
        )
        material_summary = self._build_material_groups_summary(material_groups, len(candidates), len(rag_hits))

        selected, discarded = self._split_candidates(candidates, max_results)
        ranking_order = self._ranking_order(ranking, discarded)

        selected_items = [
            self._build_selected_item(
                candidate=candidate,
                ranking=ranking,
                ranking_trace_ref=ranking_trace_ref,
                intent=intent,
            )
            for candidate in selected
        ]
        discarded_items = [
            self._build_discarded_item(
                candidate=candidate,
                ranking=ranking,
                ranking_trace_ref=ranking_trace_ref,
                intent=intent,
            )
            for candidate in self._order_discarded(discarded, ranking_order)
        ]

        metadata: Dict[str, Any] = {
            "deterministic_ordering": "selected/discarded/reasons/scoring_factors sorted per NS-RAG-019",
            "producer": "orchestrator_service",
            "iteration": self._parse_iteration_index(iteration_id),
        }
        timestamp = self._clock()
        if timestamp is not None:
            metadata["trace_timestamp"] = str(timestamp)

        return {
            "trace_id": trace_id,
            "trace_version": self.TRACE_VERSION,
            "decision_layer": self.DECISION_LAYER,
            "inputs": {
                "author_intent_ref": self._intent_ref(intent, scene_type),
                "asr_snapshot_ref": None,
                "material_groups_summary": material_summary,
                "ranking_trace_ref": ranking_trace_ref,
            },
            "scoring_factors": self._scoring_factors(ranking_trace_ref, intent),
            "selected_items": selected_items,
            "discarded_items": discarded_items,
            "reasons_catalog": self._reason_catalog(),
            "metadata": metadata,
        }

    # --- Selected / Discarded items ----------------------------------------

    def _build_selected_item(
        self,
        *,
        candidate: OrchestratorV3Candidate,
        ranking: Mapping[str, TemplateRankingResult],
        ranking_trace_ref: Optional[str],
        intent: Optional[IntentSignals],
    ) -> Dict[str, Any]:
        degradation_flags = self._degradation_flags(candidate, ranking, ranking_trace_ref)
        reasons = self._selected_reasons(
            candidate=candidate,
            degradation_flags=degradation_flags,
            ranking_trace_ref=ranking_trace_ref,
            intent=intent,
        )
        score_breakdown = self._score_breakdown(candidate)

        return {
            "item_type": "template",
            "item_id": candidate.template_id,
            "source_refs": candidate.source_refs or [],
            "score_breakdown": score_breakdown,
            "selection_reason": candidate.selection_reason,
            "penalties": list(candidate.penalties),
            "degradation_flags": degradation_flags,
            "reasons": reasons,
        }

    def _build_discarded_item(
        self,
        *,
        candidate: OrchestratorV3Candidate,
        ranking: Mapping[str, TemplateRankingResult],
        ranking_trace_ref: Optional[str],
        intent: Optional[IntentSignals],
    ) -> Dict[str, Any]:
        degradation_flags = self._degradation_flags(candidate, ranking, ranking_trace_ref)
        discard_reason_codes = self._discard_reasons(candidate, degradation_flags)
        return {
            "item_type": "template",
            "item_id": candidate.template_id,
            "source_refs": candidate.source_refs or [],
            "score_breakdown": self._score_breakdown(candidate),
            "selection_reason": candidate.selection_reason,
            "penalties": list(candidate.penalties),
            "degradation_flags": degradation_flags,
            "discard_reason_codes": discard_reason_codes,
            "reasons": self._format_reasons(
                discard_reason_codes,
                evidence_refs=self._evidence_refs(ranking_trace_ref, intent),
                notes="discarded",
            ),
        }

    # --- Helpers -----------------------------------------------------------

    def _split_candidates(
        self, candidates: Sequence[OrchestratorV3Candidate], max_results: Optional[int]
    ) -> tuple[List[OrchestratorV3Candidate], List[OrchestratorV3Candidate]]:
        if max_results is None or max_results < 0:
            return list(candidates), []
        return list(candidates[:max_results]), list(candidates[max_results:])

    def _ranking_order(
        self, ranking: Mapping[str, TemplateRankingResult], candidates: Iterable[OrchestratorV3Candidate]
    ) -> List[str]:
        if ranking:
            ordered = sorted(ranking.values(), key=lambda r: (-r.score, r.template_id))
            return [r.template_id for r in ordered]
        return [c.template_id for c in sorted(candidates, key=lambda c: c.template_id)]

    def _order_discarded(
        self, discarded: List[OrchestratorV3Candidate], ranking_order: List[str]
    ) -> List[OrchestratorV3Candidate]:
        if not discarded:
            return []
        order_index = {tid: idx for idx, tid in enumerate(ranking_order)}
        return sorted(discarded, key=lambda c: (order_index.get(c.template_id, len(order_index)), c.template_id))

    def _score_breakdown(self, candidate: OrchestratorV3Candidate) -> Dict[str, Any]:
        penalty_total = candidate.trace.get("penalty_total") if isinstance(candidate.trace, dict) else None
        breakdown_items = [
            ("total_score", candidate.total_score),
            ("template_rank_score", candidate.template_rank_score),
            ("intent_match_score", candidate.intent_match_score),
            ("fit_score", candidate.fit_score),
            ("evaluator_feedback_score", candidate.evaluator_feedback_score),
            ("retrieval_support_score", candidate.retrieval_support_score),
        ]
        if penalty_total is not None:
            breakdown_items.append(("penalty_total", penalty_total))
        return {key: value for key, value in breakdown_items}

    def _selected_reasons(
        self,
        *,
        candidate: OrchestratorV3Candidate,
        degradation_flags: Sequence[str],
        ranking_trace_ref: Optional[str],
        intent: Optional[IntentSignals],
    ) -> List[Dict[str, Any]]:
        reason_codes = {"relevance_high"}
        reason_codes.update(self._reason_codes_from_penalties(candidate.penalties))
        if degradation_flags:
            reason_codes.add("low_confidence")
        return self._format_reasons(
            reason_codes,
            evidence_refs=self._evidence_refs(ranking_trace_ref, intent),
            notes=candidate.selection_reason,
        )

    def _discard_reasons(
        self, candidate: OrchestratorV3Candidate, degradation_flags: Sequence[str]
    ) -> List[str]:
        reason_codes = {"low_confidence"}
        reason_codes.update(self._reason_codes_from_penalties(candidate.penalties))
        if candidate.penalties and not {"low_confidence", "redundancy"} & reason_codes:
            reason_codes.add("low_confidence")
        return self._order_reason_codes(reason_codes if reason_codes else {"low_confidence"})

    def _format_reasons(
        self, reason_codes: Iterable[str], *, evidence_refs: Sequence[str], notes: Optional[str]
    ) -> List[Dict[str, Any]]:
        ordered = self._order_reason_codes(reason_codes)
        return [
            {
                "reason_code": code,
                "evidence_refs": list(evidence_refs),
                "notes": notes,
            }
            for code in ordered
        ]

    def _order_reason_codes(self, reason_codes: Iterable[str]) -> List[str]:
        seen = set()
        ordered: List[str] = []
        for code in self.REASON_PRIORITY:
            if code in reason_codes and code not in seen:
                seen.add(code)
                ordered.append(code)
        for code in sorted(reason_codes):
            if code not in seen:
                ordered.append(code)
        return ordered

    def _reason_codes_from_penalties(self, penalties: Sequence[Mapping[str, Any]]) -> set[str]:
        codes: set[str] = set()
        for penalty in penalties or []:
            reason = str(penalty.get("reason") or "")
            lowered = reason.lower()
            if "policy" in lowered:
                codes.add("policy_block")
            if "redundancy" in lowered:
                codes.add("redundancy")
            if "conflict" in lowered or "scene_type" in lowered:
                codes.add("world_consistency")
            if "missing" in lowered or "degraded" in lowered or "stale" in lowered:
                codes.add("low_confidence")
        return codes

    def _degradation_flags(
        self, candidate: OrchestratorV3Candidate, ranking: Mapping[str, TemplateRankingResult], ranking_trace_ref: Optional[str]
    ) -> List[str]:
        flags: List[str] = []
        baseline = ranking.get(candidate.template_id)
        if baseline and getattr(baseline, "degraded_reasons", None):
            flags.extend(baseline.degraded_reasons)
        for penalty in candidate.penalties or []:
            reason = str(penalty.get("reason") or "")
            if "degraded" in reason or "stale" in reason:
                flags.append(reason)
        if ranking_trace_ref in {None, "ranking_trace:missing"}:
            flags.append("ranking_trace_missing")
        return list(dict.fromkeys(flags))

    def _evidence_refs(self, ranking_trace_ref: Optional[str], intent: Optional[IntentSignals]) -> List[str]:
        refs: List[str] = []
        if ranking_trace_ref:
            refs.append(ranking_trace_ref)
        else:
            refs.append("ranking_trace:missing")
        if intent:
            refs.append("intent_signals")
        return refs

    # --- Inputs / metadata -------------------------------------------------

    def _build_material_groups_summary(
        self, groups: Sequence[AuthorRagPatternGroup], template_count: int, rag_hit_count: int
    ) -> List[Dict[str, Any]]:
        summary = {
            key: {"group_key": key, "count": 0, "coverage_notes": None} for key in self.MATERIAL_GROUP_KEYS
        }
        summary["template_context"]["count"] = template_count
        summary["worldbook_context"]["count"] = rag_hit_count

        for group in groups or []:
            key = self._canonical_group_key(getattr(group, "id", None) or getattr(group, "label", None))
            if key and key in summary:
                summary[key]["count"] = len(group.hits or [])
                summary[key]["coverage_notes"] = group.description

        return [summary[key] for key in self.MATERIAL_GROUP_KEYS]

    def _canonical_group_key(self, raw: Optional[str]) -> Optional[str]:
        if not raw:
            return None
        normalized = str(raw).strip().lower()
        for key in self.MATERIAL_GROUP_KEYS:
            if normalized == key or normalized.replace("_", "") == key.replace("_", ""):
                return key
        return None

    def _resolve_ranking_trace_ref(self, ranking: Mapping[str, TemplateRankingResult]) -> str:
        for item in ranking.values():
            trace = getattr(item, "trace", None) or {}
            trace_id = trace.get("trace_id") if isinstance(trace, dict) else None
            if trace_id:
                return str(trace_id)
        return "ranking_trace:missing"

    def _trace_id(
        self,
        *,
        orchestrator_version: str,
        request_id: Optional[str],
        project_id: Optional[str],
        novel_id: Optional[str],
        scene_type: Optional[str],
        iteration_id: str,
    ) -> str:
        components = [
            self.DECISION_LAYER,
            orchestrator_version,
            request_id,
            project_id,
            novel_id,
            scene_type,
            iteration_id,
        ]
        filtered = [str(c) for c in components if c]
        return "|".join(filtered) if filtered else self.DECISION_LAYER

    def _build_trace_id(
        self,
        *,
        project_id: Optional[str],
        novel_id: Optional[str],
        scene_type: Optional[str],
        iteration_id: str,
        orchestrator_version: str,
        request_id: Optional[str],
    ) -> str:
        return self._trace_id(
            orchestrator_version=orchestrator_version,
            request_id=request_id,
            project_id=project_id,
            novel_id=novel_id,
            scene_type=scene_type,
            iteration_id=iteration_id,
        )

    def _intent_ref(self, intent: Optional[IntentSignals], scene_type: Optional[str]) -> Optional[str]:
        if not intent:
            return scene_type
        parts = [scene_type or None]
        dump = intent.model_dump(exclude_none=True)
        if dump:
            parts.append("|".join(f"{k}:{v}" for k, v in sorted(dump.items())))
        filtered = [p for p in parts if p]
        return "|".join(filtered) if filtered else None

    def _scoring_factors(
        self, ranking_trace_ref: Optional[str], intent: Optional[IntentSignals]
    ) -> List[Dict[str, Any]]:
        factors = [
            {
                "code": "baseline_rank",
                "name": "Template ranking",
                "weight": 0.30,
                "evidence_refs": [ranking_trace_ref or "ranking_trace:missing"],
                "notes": "NS-RAG-046 baseline score",
                "explain_only": False,
            },
            {
                "code": "intent_alignment",
                "name": "Intent alignment",
                "weight": 0.25,
                "evidence_refs": ["intent_signals" if intent else "intent_signals:missing"],
                "notes": "tone/tension_curve/pacing_expectation/emotional_arc",
                "explain_only": False,
            },
            {
                "code": "pattern_fit",
                "name": "Pattern fit",
                "weight": 0.20,
                "evidence_refs": ["material_groups_summary[template_context]"],
                "notes": "pattern_fit signals",
                "explain_only": True,
            },
            {
                "code": "evaluator_feedback",
                "name": "Evaluator feedback",
                "weight": 0.15,
                "evidence_refs": ["evaluator_context"],
                "notes": "scene evaluator mode/score influence",
                "explain_only": True,
            },
            {
                "code": "retrieval_support",
                "name": "Retrieval support",
                "weight": 0.10,
                "evidence_refs": ["ranking_trace_ref", "rag_hits"],
                "notes": "RAG evidence coverage",
                "explain_only": True,
            },
        ]
        return sorted(factors, key=lambda f: f["code"])

    def _reason_catalog(self) -> List[Dict[str, Any]]:
        descriptions = {
            "relevance_high": "selected for high relevance/score",
            "conflict_fit": "aligns with conflict/scene fit",
            "beat_coverage": "covers required beats/patterns",
            "world_consistency": "fits scene/world constraints",
            "character_alignment": "aligns with intent/character signals",
            "redundancy": "duplicate or less needed candidate",
            "low_confidence": "insufficient signals or degraded inputs",
            "policy_block": "blocked by policy/guardrails",
        }
        return [
            {"reason_code": code, "description": descriptions.get(code), "evidence_links": ["inputs", "scoring_factors"]}
            for code in self.REASON_PRIORITY
        ]

    def _parse_iteration_index(self, iteration_id: str) -> int:
        parts = [p for p in str(iteration_id).split("_") if p.isdigit()]
        if not parts:
            return 0
        try:
            return int(parts[-1]) if parts else 0
        except ValueError:
            return 0


__all__ = ["DecisionTrace", "OrchestratorDecisionTraceBuilder"]
