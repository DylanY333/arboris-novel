from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from ...schemas.template_ranking import TemplateRankingResult, TemplateSubscores


class TemplateRankingService:
    """
    Conflict-aware Template Ranking implementation (NS-RAG-046).
    - Computes weighted conflict scores with gate modifiers and coverage bonus.
    - Blends pattern_feature coverage, CE/TOON alignment, quality/source reliability, and context match.
    - Applies penalties and returns traceable TemplateRankingResult objects.
    """

    DEFAULT_TAXONOMY_WEIGHTS: Dict[str, float] = {
        # NS-RAG-044-C ConflictRanking-Weights
        "interpersonal_conflict": 0.22,
        "internal_struggle": 0.15,
        "power_imbalance": 0.18,
        "threat_response": 0.15,
        "betrayal": 0.16,
        "moral_dilemma": 0.17,
        # Legacy labels retained for backward compatibility (TODO: deprecate)
        "character-vs-character": 0.22,
        "character-vs-self": 0.15,
        "character-vs-environment/force": 0.14,
        "character-vs-system/institution": 0.16,
        "power-imbalance": 0.18,
        "threat-counteraction chain": 0.15,
    }
    TAXONOMY_ALIASES: Dict[str, str] = {
        "character_vs_character": "interpersonal_conflict",
        "interpersonal_conflict": "interpersonal_conflict",
        "character_vs_self": "internal_struggle",
        "internal_struggle": "internal_struggle",
        "power_imbalance": "power_imbalance",
        "threat_counteraction": "threat_response",
        "threat_counteraction_chain": "threat_response",
        "threat_response": "threat_response",
        "character_vs_environment/force": "threat_response",
        "character_vs_environment": "threat_response",
        "betrayal": "betrayal",
        "character_vs_system/institution": "betrayal",
        "character_vs_system": "betrayal",
        "moral_dilemma": "moral_dilemma",
        "moral-dilemma": "moral_dilemma",
    }

    HIGH_TENSION_SCENES = {"confrontation", "showdown", "betrayal"}

    def __init__(self, taxonomy_weights: Optional[Mapping[str, float]] = None) -> None:
        canonical_weights: Dict[str, float] = {}
        for key, value in self.DEFAULT_TAXONOMY_WEIGHTS.items():
            canonical = self._canonical_taxonomy_key(key)
            if canonical:
                canonical_weights[canonical] = float(value)
        if taxonomy_weights:
            for key, value in taxonomy_weights.items():
                canonical = self._canonical_taxonomy_key(key)
                if canonical:
                    canonical_weights[canonical] = float(value)
        self.taxonomy_weights = canonical_weights

    def rank_templates(
        self,
        templates: Sequence[Mapping[str, Any]],
        *,
        intent_features: Optional[Sequence[str]] = None,
        context_match_score: Optional[float] = None,
    ) -> List[TemplateRankingResult]:
        """
        Rank templates by total_score; stable deterministic ordering.
        """
        results = [
            self.score_template(
                template,
                intent_features=intent_features,
                context_match_score=context_match_score,
            )
            for template in templates
        ]
        results.sort(key=lambda r: (-r.score, r.template_id))
        return results

    def score_template(
        self,
        template: Mapping[str, Any],
        *,
        intent_features: Optional[Sequence[str]] = None,
        context_match_score: Optional[float] = None,
    ) -> TemplateRankingResult:
        pattern_feature_score, coverage_score, alignment_score = self._compute_pattern_feature_score(
            template, intent_features
        )
        conflict_score, conflict_trace, has_conflict, degraded_reasons = self._compute_conflict_score(template)
        quality_reliability_score = self._compute_quality_reliability_score(template)
        resolved_context_score, context_penalty = self._resolve_context_score(template, context_match_score)

        # NS-RAG-044-C ConflictRanking-MultiObjective
        pattern_norm = pattern_feature_score
        toon_alignment = self._toon_alignment_score(template, alignment_score, conflict_trace)
        ce_coherence = self._ce_coherence_score(quality_reliability_score, resolved_context_score)

        subscores = {
            "conflict": round(conflict_score * 100, 4),
            "pattern": round(pattern_norm * 100, 4),
            "toon": round(toon_alignment * 100, 4),
            "ce": round(ce_coherence * 100, 4),
        }

        penalties, more_degraded = self._collect_penalties(
            template,
            conflict_score=conflict_score,
            conflict_trace=conflict_trace,
            has_conflict=has_conflict,
            context_penalty=context_penalty,
        )
        degraded_reasons.extend(more_degraded)
        risk_penalties = sum(p.get("value", 0) for p in penalties)

        raw_total = subscores["conflict"] + subscores["pattern"] + subscores["toon"] + subscores["ce"] - risk_penalties
        total_score = self._clamp(raw_total, 0.0, 100.0)

        weight_profile_id = self._resolve_weight_profile(template, conflict_trace)
        source_refs = list(template.get("source_refs") or [])

        return TemplateRankingResult(
            template_id=str(template.get("template_id") or template.get("id") or "template"),
            scene_type=template.get("scene_type"),
            score=round(total_score, 4),
            subscores=TemplateSubscores(**subscores),
            penalties=penalties,
            conflict_trace=conflict_trace,
            source_refs=source_refs,
            weight_profile_id=weight_profile_id,
            degraded_reasons=list(dict.fromkeys(degraded_reasons)),
            total_score=round(total_score, 4),
            pattern_feature_score=round(pattern_feature_score, 4),
            conflict_score=round(conflict_score, 4),
            quality_reliability_score=round(quality_reliability_score, 4),
            context_match_score=round(resolved_context_score, 4),
            applied_penalties=penalties,
            trace={
                "coverage_score": coverage_score,
                "alignment_score": alignment_score,
                "risk_penalties": risk_penalties,
                "raw_subscores": subscores,
            },
        )

    # --- Core component scoring -------------------------------------------------

    def _compute_pattern_feature_score(
        self, template: Mapping[str, Any], intent_features: Optional[Sequence[str]]
    ) -> Tuple[float, float, float]:
        features = template.get("pattern_features") or []
        feature_names = [self._normalize_label(self._extract_feature_name(f)) for f in features]
        intent = [self._normalize_label(f) for f in intent_features or []]
        intent_set = {f for f in intent if f}

        if intent_set:
            matched = sum(1 for name in feature_names if name and name in intent_set)
            coverage_score = matched / len(intent_set)
        else:
            coverage_score = 0.6 if feature_names else 0.0

        alignment_score = self._alignment_score(features, template.get("beats"))
        pattern_feature_score = self._clamp(0.75 * coverage_score + 0.25 * alignment_score, 0.0, 1.0)
        return pattern_feature_score, coverage_score, alignment_score

    def _compute_conflict_score(
        self, template: Mapping[str, Any]
    ) -> Tuple[float, List[Dict[str, Any]], bool, List[str]]:
        conflict_signals = self._extract_conflict_signals(template)
        trace: List[Dict[str, Any]] = []
        conflict_score = 0.0
        degraded_reasons: List[str] = []

        for signal in conflict_signals:
            raw_taxonomy = signal.get("taxonomy") or signal.get("taxonomy_label") or signal.get("category") or ""
            taxonomy = self._canonical_taxonomy_key(raw_taxonomy)
            if not taxonomy:
                continue
            normalized_score = float(signal.get("normalized_score") or signal.get("score") or 0.0)
            gate = str(signal.get("gate_state") or signal.get("gate") or "weak").lower()
            multiplier, gate_intensity = self._gate_multiplier(gate, degraded_reasons)
            weight = self.taxonomy_weights.get(taxonomy, 0.0)
            weighted_score = weight * normalized_score * multiplier
            conflict_score += weighted_score

            coverage_flag = bool(signal.get("coverage_flag") or signal.get("cumulative_flag"))

            trace.append(
                {
                    "taxonomy": taxonomy,
                    "taxonomy_raw": self._normalize_label(raw_taxonomy),
                    "normalized_score": normalized_score,
                    "gate": gate,
                    "gate_intensity": gate_intensity,
                    "weight": weight,
                    "weighted_score": weighted_score,
                    "coverage_flag": coverage_flag,
                    "power_delta": signal.get("power_delta"),
                    "threat_only": signal.get("threat_only"),
                    "counteraction_present": signal.get("counteraction_present"),
                    "weight_profile_id": signal.get("weight_profile_id") or signal.get("weight_profile"),
                    "ruleset_version": signal.get("ruleset_version"),
                    "source_ids": signal.get("source_ids") or signal.get("source_refs"),
                }
            )

        has_conflict = bool(trace)
        if self._has_escalation_coverage(template, trace):
            conflict_score *= 1.1

        conflict_score = self._clamp(conflict_score, 0.0, 1.0)
        return conflict_score, trace, has_conflict, degraded_reasons

    def _compute_quality_reliability_score(self, template: Mapping[str, Any]) -> float:
        quality_raw = template.get("quality_score")
        if quality_raw is None:
            quality_norm = 0.6
        else:
            quality_norm = float(quality_raw)
            if quality_norm > 1:
                quality_norm /= 100.0
        quality_norm = self._clamp(quality_norm, 0.0, 1.0)

        refs = template.get("source_refs") or []
        if not refs:
            reliability = 0.5
        else:
            scores = [
                ref.get("reliability")
                or ref.get("confidence")
                or ref.get("freshness_score")
                or 0.8
                for ref in refs
            ]
            reliability = sum(float(s) for s in scores) / len(scores)
        reliability = self._clamp(reliability, 0.0, 1.0)

        return self._clamp(0.6 * quality_norm + 0.4 * reliability, 0.0, 1.0)

    def _ce_coherence_score(self, quality_reliability_score: float, context_score: float) -> float:
        """
        CE coherence blends quality/reliability with context alignment.  # NS-RAG-044-C ConflictRanking-MultiObjective
        """

        return self._clamp(0.6 * quality_reliability_score + 0.4 * context_score, 0.0, 1.0)

    def _toon_alignment_score(
        self, template: Mapping[str, Any], alignment_score: float, conflict_trace: List[Dict[str, Any]]
    ) -> float:
        """
        TOON alignment prefers beat-aligned features plus escalation coverage.  # NS-RAG-044-C ConflictRanking-MultiObjective
        """

        coverage_bonus = 0.1 if self._has_escalation_coverage(template, conflict_trace) else 0.0
        return self._clamp(0.7 * alignment_score + coverage_bonus, 0.0, 1.0)

    def _resolve_context_score(
        self, template: Mapping[str, Any], context_match_score: Optional[float]
    ) -> Tuple[float, Optional[Dict[str, Any]]]:
        if context_match_score is None:
            if "context_match_score" in template:
                context_score = float(template.get("context_match_score") or 0.0)
                penalty = None
            else:
                context_score = 0.6
                penalty = {"type": "context_missing", "value": 3, "reason": "defaulted_to_0.6"}
        else:
            context_score = float(context_match_score)
            penalty = None
        return self._clamp(context_score, 0.0, 1.0), penalty

    # --- Penalties & helpers ----------------------------------------------------

    def _collect_penalties(
        self,
        template: Mapping[str, Any],
        *,
        conflict_score: float,
        conflict_trace: List[Dict[str, Any]],
        has_conflict: bool,
        context_penalty: Optional[Dict[str, Any]],
    ) -> Tuple[List[Dict[str, Any]], List[str]]:
        penalties: List[Dict[str, Any]] = []
        degraded_reasons: List[str] = []
        beats = template.get("beats") or []
        scene_type = self._normalize_label(template.get("scene_type") or "")
        intensity = self._conflict_intensity_from_trace(conflict_trace) if conflict_trace else None

        if not has_conflict:
            penalties.append(
                {"type": "conflict_absent", "value": 6, "reason": "no conflict signals from detector"}
            )
        else:
            if intensity == "very_weak":
                penalties.append({"type": "very_weak_conflict", "value": 25, "reason": "conflict gate degraded"})  # NS-RAG-044-C ConflictRanking-Penalties
            elif intensity == "weak":
                penalties.append({"type": "weak_conflict", "value": 10, "reason": "conflict gate weak"})  # NS-RAG-044-C ConflictRanking-Penalties

        if scene_type in self.HIGH_TENSION_SCENES and conflict_score < 0.45:
            penalties.append({"type": "low_conflict_penalty", "value": 8, "reason": "high-tension scene"})

        if self._has_missing_threat_chain(conflict_trace):
            penalties.append({"type": "missing_threat_chain_penalty", "value": 5, "reason": "threat without counteraction"})

        if self._power_misaligned(conflict_trace, conflict_score):
            penalties.append({"type": "power_misalignment_penalty", "value": 4, "reason": "power delta misaligned with escalation"})

        if len(beats) > 6 and (not conflict_trace or intensity in {"weak", "very_weak"}):
            penalties.append({"type": "coverage_gap_penalty", "value": 6, "reason": "long beats but weak conflict coverage"})
            degraded_reasons.append("coverage_gap")

        if context_penalty:
            penalties.append(context_penalty)

        return penalties, degraded_reasons

    def _conflict_intensity_from_trace(self, conflict_trace: List[Dict[str, Any]]) -> Optional[str]:
        gates = {
            g
            for entry in conflict_trace
            for g in [str(entry.get("gate_intensity") or entry.get("gate") or "").lower()]
            if g
        }
        if any(g in {"very_weak", "degraded", "ce-missing", "missing"} for g in gates):
            return "very_weak"
        if any("weak" in g for g in gates):
            return "weak"
        if gates:
            return "strong"
        return None

    def _alignment_score(self, features: Iterable[Any], beats: Optional[Sequence[Mapping[str, Any]]]) -> float:
        feats = list(features or [])
        if not feats:
            return 0.0

        aligned = 0
        for feat in feats:
            if not isinstance(feat, Mapping):
                continue
            if feat.get("aligned_beats") or feat.get("beat_span") or feat.get("beat_ids"):
                aligned += 1
            elif feat.get("source") == "ce" and beats:
                # CE-origin features with beats present count as loosely aligned.
                aligned += 0.5
        return self._clamp(aligned / len(feats), 0.0, 1.0)

    def _extract_conflict_signals(self, template: Mapping[str, Any]) -> List[Mapping[str, Any]]:
        if template.get("conflict_features"):
            return list(template["conflict_features"])
        if template.get("conflict_signals"):
            return list(template["conflict_signals"])
        ranking_trace = template.get("ranking_trace") or {}
        if isinstance(ranking_trace, Mapping) and ranking_trace.get("conflict_trace"):
            return list(ranking_trace["conflict_trace"])
        features = template.get("pattern_features") or []
        conflict_like = []
        for feat in features:
            if isinstance(feat, Mapping) and (
                feat.get("taxonomy") or feat.get("taxonomy_label") or feat.get("category")
            ):
                conflict_like.append(feat)
        return conflict_like

    def _gate_multiplier(self, gate: str, degraded_reasons: List[str]) -> Tuple[float, str]:
        gate_normalized = gate.lower().strip()
        if gate_normalized in {"strong", "high"}:
            return 1.0, "strong"
        if gate_normalized == "weak":
            return 0.75, "weak"
        if gate_normalized in {"degraded", "very_weak", "ce-missing", "missing"}:
            degraded_reasons.append("conflict_degraded")
            return 0.6, "very_weak"
        return 0.7, "weak"

    def _has_escalation_coverage(
        self, template: Mapping[str, Any], conflict_trace: List[Dict[str, Any]]
    ) -> bool:
        if any(item.get("coverage_flag") for item in conflict_trace):
            return True
        beats = template.get("beats") or []
        consecutive = 0
        for beat in beats:
            label = self._normalize_label(
                beat.get("label") or beat.get("name") or beat.get("taxonomy") or beat.get("type") or ""
            )
            if "escalation" in label:
                consecutive += 1
                if consecutive >= 2:
                    return True
            else:
                consecutive = 0
        return False

    def _has_missing_threat_chain(self, conflict_trace: List[Dict[str, Any]]) -> bool:
        for entry in conflict_trace:
            taxonomy = entry.get("taxonomy") or ""
            if "threat" in taxonomy:
                if entry.get("threat_only") or entry.get("counteraction_present") is False:
                    return True
        return False

    def _power_misaligned(self, conflict_trace: List[Dict[str, Any]], conflict_score: float) -> bool:
        if conflict_score < 0.5:
            return False
        deltas = [entry.get("power_delta") for entry in conflict_trace if entry.get("power_delta") is not None]
        if not deltas:
            return False
        max_delta = max(float(d) for d in deltas)
        return max_delta <= 0.0

    def _resolve_weight_profile(
        self, template: Mapping[str, Any], conflict_trace: List[Dict[str, Any]]
    ) -> Optional[str]:
        if template.get("weight_profile_id"):
            return str(template["weight_profile_id"])
        for entry in conflict_trace:
            profile = entry.get("weight_profile_id") or entry.get("weight_profile")
            if profile:
                return str(profile)
        return None

    def _extract_feature_name(self, feature_obj: Any) -> str:
        if isinstance(feature_obj, Mapping):
            return str(
                feature_obj.get("feature")
                or feature_obj.get("name")
                or feature_obj.get("label")
                or feature_obj.get("id")
                or ""
            )
        return str(feature_obj or "")

    def _canonical_taxonomy_key(self, label: Any) -> str:
        normalized = self._normalize_label(label)
        if not normalized:
            return ""
        return self.TAXONOMY_ALIASES.get(normalized, normalized)

    def _normalize_label(self, label: Any) -> str:
        text = str(label or "").strip().lower()
        for sep in (" ", "-", "/"):
            text = text.replace(sep, "_")
        return text

    @staticmethod
    def _clamp(value: float, min_value: float, max_value: float) -> float:
        return max(min_value, min(max_value, float(value)))


__all__ = ["TemplateRankingService"]
