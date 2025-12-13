from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from app.schemas.scene_evaluator import DimensionScore, SceneEvaluationResult


class SceneEvaluatorV1:
    """Deterministic, rule-based evaluator for NS-EVAL-001."""

    HOOK_WEIGHT = 0.22
    PACING_WEIGHT = 0.2
    CONFLICT_WEIGHT = 0.2
    EMOTION_WEIGHT = 0.18
    CLARITY_WEIGHT = 0.2

    def __init__(self) -> None:
        self.hook_keywords = tuple(
            sorted(
                {
                    "alarm",
                    "cliff",
                    "danger",
                    "mystery",
                    "secret",
                    "shadow",
                    "storm",
                    "sudden",
                    "threat",
                    "whisper",
                }
            )
        )
        self.conflict_keywords = tuple(
            sorted(
                {
                    "argue",
                    "attack",
                    "battle",
                    "betray",
                    "chase",
                    "clash",
                    "duel",
                    "enemy",
                    "fight",
                    "kill",
                    "pressure",
                    "threat",
                    "versus",
                    "wound",
                }
            )
        )
        self.positive_words = tuple(sorted({"hope", "calm", "smile", "gentle", "warm", "relief", "joy", "love"}))
        self.negative_words = tuple(sorted({"fear", "blood", "cold", "cry", "angry", "alone", "dead", "rage", "pain"}))

    def evaluate(self, scene_input: Dict[str, Any]) -> SceneEvaluationResult:
        text: str = (scene_input.get("text") or "").strip()
        ce_summary = scene_input.get("ce_summary")
        ce_signals = self._normalize_signals(scene_input.get("ce_signals"))
        pattern_features = self._normalize_signals(scene_input.get("pattern_features"))
        beats = scene_input.get("beats") or []
        emotional_valence = scene_input.get("emotional_valence")
        metadata = scene_input.get("metadata") or {}
        scene_type = scene_input.get("scene_type")
        partial_beats = bool(metadata.get("partial_beats"))

        metrics = self._analyze_text(text)
        has_ce = bool(ce_summary or ce_signals)
        has_toon = bool(beats or emotional_valence)
        mode = "full" if has_ce and has_toon else "degraded"

        warnings: List[str] = []
        if not text:
            warnings.append("missing_scene_text")
        if not has_ce:
            warnings.append("missing_ce_signals")
        if not has_toon:
            warnings.append("missing_toon_signals")
        if partial_beats:
            warnings.append("partial_beats")

        hook_score, hook_rationale, hook_evidence = self._score_hook(
            metrics, ce_signals, pattern_features, bool(beats), partial_beats
        )
        pacing_score, pacing_rationale, pacing_evidence = self._score_pacing(
            metrics, bool(beats), partial_beats
        )
        conflict_score, conflict_rationale, conflict_evidence = self._score_conflict(
            text.lower(), ce_signals + pattern_features, len(beats)
        )
        emotion_score, emotion_rationale, emotion_evidence = self._score_emotion(
            text, emotional_valence, metrics
        )
        clarity_score, clarity_rationale, clarity_evidence = self._score_clarity(metrics, has_toon)

        overall = round(
            (
                hook_score * self.HOOK_WEIGHT
                + pacing_score * self.PACING_WEIGHT
                + conflict_score * self.CONFLICT_WEIGHT
                + emotion_score * self.EMOTION_WEIGHT
                + clarity_score * self.CLARITY_WEIGHT
            )
            * 10,
            1,
        )

        scene_scores = {
            "hook_strength": DimensionScore(score=hook_score, rationale=hook_rationale, evidence=hook_evidence),
            "pacing_tightness": DimensionScore(score=pacing_score, rationale=pacing_rationale, evidence=pacing_evidence),
            "conflict_intensity": DimensionScore(
                score=conflict_score, rationale=conflict_rationale, evidence=conflict_evidence
            ),
            "emotional_curve": DimensionScore(score=emotion_score, rationale=emotion_rationale, evidence=emotion_evidence),
            "clarity_coherence": DimensionScore(
                score=clarity_score, rationale=clarity_rationale, evidence=clarity_evidence
            ),
        }

        inputs_used = {
            "ce_signals": ce_signals,
            "pattern_features": pattern_features,
            "beat_count": len(beats),
            "emotional_valence": emotional_valence or {},
            "scene_type": scene_type,
            "ce_summary_present": bool(ce_summary),
            "partial_beats": partial_beats,
        }

        return SceneEvaluationResult(
            overall_score=overall,
            scene_scores=scene_scores,
            mode=mode,
            warnings=warnings,
            inputs_used=inputs_used,
            rubric_refs=["scene_evaluator_spec_v1"],
        )

    def to_evaluator_context(self, result: SceneEvaluationResult) -> Dict[str, Any]:
        context = result.to_evaluator_context()
        ordered_scores = {name: context["scene_scores"][name] for name in sorted(context["scene_scores"])}

        return {
            "overall_score": context["overall_score"],
            "scene_scores": ordered_scores,
            "mode": context["mode"],
            "warnings": list(context.get("warnings", [])),
            "rubric_refs": list(context.get("rubric_refs", [])),
            "suggested_edits": list(context.get("suggested_edits", [])),
            "inputs_used": self._ordered_inputs_used(context.get("inputs_used", {})),
        }

    # ------------------------------------------------------------------
    # Scoring helpers
    # ------------------------------------------------------------------
    def _score_hook(
        self,
        metrics: Dict[str, Any],
        ce_signals: List[str],
        pattern_features: List[str],
        beats_present: bool,
        partial_beats: bool,
    ) -> Tuple[float, str, List[str]]:
        if metrics["word_count"] == 0:
            return 0.0, "no scene text provided", []

        score = 2.0
        rationale: List[str] = []
        evidence: List[str] = []

        opening_len = metrics["first_sentence_words"]
        if 6 <= opening_len <= 18:
            score += 3.0
            rationale.append("opening sentence is concise")
        elif opening_len > 0:
            score += 1.8
            rationale.append("opening sentence provides setup")
        else:
            rationale.append("opening sentence missing")

        if metrics["has_question"]:
            score += 1.0
            evidence.append("question in opening")
        if metrics["has_exclaim"]:
            score += 0.5
            evidence.append("exclamation in opening")

        hook_hits = self._keyword_hits(metrics["first_block_text"], self.hook_keywords)
        if hook_hits:
            boost = min(2.5, 0.6 * hook_hits)
            score += boost
            evidence.append(f"hook keywords x{hook_hits}")

        if "hook" in ce_signals or "cliff" in pattern_features:
            score += 1.2
            rationale.append("CE/TOON signals emphasize hook")
        elif ce_signals:
            score += 0.6
            rationale.append("general CE signals present")
        else:
            rationale.append("no CE cues for hook")

        if beats_present:
            score += 0.5
            rationale.append("beats provide early structure")
        if partial_beats:
            score -= 1.0
            rationale.append("partial beats reduce confidence")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_pacing(self, metrics: Dict[str, Any], beats_present: bool, partial_beats: bool) -> Tuple[float, str, List[str]]:
        if metrics["word_count"] == 0:
            return 0.0, "no scene text provided", []

        score = 3.0
        rationale: List[str] = []
        evidence: List[str] = []

        avg_len = metrics["avg_sentence_length"]
        if avg_len <= 12:
            score += 3.0
            rationale.append("sentences are crisp")
        elif avg_len <= 18:
            score += 2.2
            rationale.append("sentences stay tight")
        elif avg_len <= 25:
            score += 1.2
            rationale.append("moderate pacing")
        else:
            score -= 0.5
            rationale.append("long sentences slow pacing")

        if metrics["long_sentence_count"]:
            penalty = min(2.0, 0.6 * metrics["long_sentence_count"])
            score -= penalty
            rationale.append(f"long sentences x{metrics['long_sentence_count']}")

        if metrics["words_per_paragraph"] <= 120:
            score += 0.6
            evidence.append("paragraphs compact")
        else:
            score -= 0.6
            rationale.append("dense paragraph structure")

        if beats_present:
            score += 0.6
            rationale.append("beats anchor pacing")
        if partial_beats:
            score -= 1.0
            rationale.append("partial beats weaken pacing confidence")
        if metrics["word_count"] < 40:
            score -= 0.4
            rationale.append("short text limits pacing assessment")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_conflict(
        self, text_lower: str, signals: List[str], beat_count: int
    ) -> Tuple[float, str, List[str]]:
        if not text_lower:
            return 0.0, "no scene text provided", []

        score = 2.5
        rationale: List[str] = []
        evidence: List[str] = []

        keyword_hits = self._keyword_hits(text_lower, self.conflict_keywords)
        if keyword_hits:
            score += min(4.5, 0.7 * keyword_hits)
            evidence.append(f"conflict keywords x{keyword_hits}")
        else:
            rationale.append("no explicit conflict terms detected")

        signal_hits = sum(
            1 for f in signals if "conflict" in f or "clash" in f or "fight" in f or "rival" in f or "betray" in f
        )
        if signal_hits:
            score += min(3.0, 0.8 * signal_hits)
            rationale.append("CE/TOON conflict cues present")

        if beat_count >= 2:
            score += 0.8
            rationale.append("beats provide opposing actions")

        if not keyword_hits and not signal_hits:
            score -= 0.5

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_emotion(
        self, text: str, emotional_valence: Optional[Dict[str, Any]], metrics: Dict[str, Any]
    ) -> Tuple[float, str, List[str]]:
        if not text:
            return 0.0, "no scene text provided", []

        score = 3.0
        rationale: List[str] = []
        evidence: List[str] = []

        start_valence, end_valence, swing = self._valence_curve(text)
        if swing > 0:
            score += min(3.0, swing * 4.0)
            rationale.append("emotional shift detected across scene")
        else:
            rationale.append("stable emotional tone")

        if start_valence is not None:
            evidence.append(f"start_valence={start_valence:.2f}")
        if end_valence is not None:
            evidence.append(f"end_valence={end_valence:.2f}")

        if emotional_valence and start_valence is not None and end_valence is not None:
            expected = self._expected_curve_direction(
                str(emotional_valence.get("shape") or emotional_valence.get("trajectory") or "").lower()
            )
            if expected == 0:
                rationale.append("no explicit emotional curve target")
            elif expected > 0 and end_valence >= start_valence:
                score += 0.8
                rationale.append("valence trend matches rise shape")
            elif expected < 0 and end_valence <= start_valence:
                score += 0.8
                rationale.append("valence trend matches fall shape")
            else:
                score -= 0.8
                rationale.append("valence trend diverges from expected shape")
        elif emotional_valence:
            rationale.append("emotional curve provided but valence incomplete")

        if metrics["word_count"] < 40:
            score -= 0.5
            rationale.append("short text limits emotional arc")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_clarity(self, metrics: Dict[str, Any], has_toon: bool) -> Tuple[float, str, List[str]]:
        if metrics["word_count"] == 0:
            return 0.0, "no scene text provided", []

        score = 4.0
        rationale: List[str] = []
        evidence: List[str] = []

        diversity = metrics["lexical_diversity"]
        if 0.35 <= diversity <= 0.65:
            score += 2.0
            rationale.append("balanced lexical diversity")
        elif 0.25 <= diversity <= 0.75:
            score += 1.0
            rationale.append("acceptable lexical diversity")
        else:
            rationale.append("repetitive wording")

        avg_len = metrics["avg_sentence_length"]
        if avg_len <= 20:
            score += 1.0
            rationale.append("sentence length supports readability")
        elif avg_len >= 28:
            score -= 1.0
            rationale.append("very long sentences reduce clarity")

        if metrics["long_sentence_count"]:
            penalty = min(2.0, 0.5 * metrics["long_sentence_count"])
            score -= penalty
            rationale.append(f"long sentences x{metrics['long_sentence_count']}")
        if metrics["short_sentence_count"] >= 2:
            score += 0.4
            rationale.append("mix of shorter sentences aids coherence")
        if metrics["word_count"] < 40:
            score -= 0.6
            rationale.append("very short text limits clarity checks")

        if has_toon:
            score += 0.3
            evidence.append("TOON/context provided")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    # ------------------------------------------------------------------
    # Text analysis helpers
    # ------------------------------------------------------------------
    def _analyze_text(self, text: str) -> Dict[str, Any]:
        clean = text or ""
        words = re.findall(r"[A-Za-z0-9']+|[\\u4e00-\\u9fff]+", clean.lower())
        sentences = [s.strip() for s in re.split(r"[.!?！？。;；]+", clean) if s.strip()]
        paragraphs = [p.strip() for p in clean.split("\n") if p.strip()]

        word_count = len(words)
        sentence_count = max(1, len(sentences))
        avg_sentence_length = word_count / sentence_count if sentence_count else float(word_count)
        long_sentence_count = sum(1 for s in sentences if len(s.split()) > 30)
        short_sentence_count = sum(1 for s in sentences if 1 < len(s.split()) <= 6)
        words_per_paragraph = word_count / max(1, len(paragraphs) or 1)

        first_sentence = sentences[0] if sentences else ""
        first_sentence_words = len(re.findall(r"[A-Za-z0-9']+|[\\u4e00-\\u9fff]+", first_sentence))
        first_block = " ".join(sentences[:2]) if sentences else ""

        return {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "avg_sentence_length": avg_sentence_length,
            "long_sentence_count": long_sentence_count,
            "short_sentence_count": short_sentence_count,
            "words_per_paragraph": words_per_paragraph,
            "first_sentence_words": first_sentence_words,
            "first_block_text": first_block.lower(),
            "has_question": "?" in first_sentence or "？" in first_sentence,
            "has_exclaim": "!" in first_sentence or "！" in first_sentence,
            "lexical_diversity": (len(set(words)) / word_count) if word_count else 0.0,
        }

    def _valence_curve(self, text: str) -> Tuple[Optional[float], Optional[float], float]:
        sentences = [s.strip() for s in re.split(r"[.!?！？。;；]+", text or "") if s.strip()]
        if not sentences:
            return None, None, 0.0
        midpoint = max(1, len(sentences) // 2)
        first_half = " ".join(sentences[:midpoint])
        second_half = " ".join(sentences[midpoint:])
        start_valence = self._valence(first_half)
        end_valence = self._valence(second_half)
        swing = abs(end_valence - start_valence) if start_valence is not None and end_valence is not None else 0.0
        return start_valence, end_valence, swing

    def _valence(self, text: str) -> Optional[float]:
        tokens = re.findall(r"[A-Za-z0-9']+|[\\u4e00-\\u9fff]+", text.lower())
        if not tokens:
            return None
        pos = sum(1 for t in tokens if t in self.positive_words)
        neg = sum(1 for t in tokens if t in self.negative_words)
        total = pos + neg
        if total == 0:
            return 0.0
        return (pos - neg) / total

    def _expected_curve_direction(self, shape: str) -> int:
        if not shape:
            return 0
        if "rise" in shape or "up" in shape:
            return 1
        if "fall" in shape or "down" in shape:
            return -1
        if "crash" in shape and "recover" in shape:
            return 1
        return 0

    def _keyword_hits(self, text: str, keywords: Sequence[str]) -> int:
        total = 0
        for kw in keywords:
            if not kw:
                continue
            total += text.count(kw)
        return total

    def _normalize_signals(self, raw: Optional[Sequence[Any]]) -> List[str]:
        if not raw:
            return []
        normalized: List[str] = []
        for item in raw:
            key: Optional[str] = None
            if isinstance(item, str):
                key = item
            elif isinstance(item, dict):
                key = item.get("feature") or item.get("name") or item.get("label")
            elif hasattr(item, "feature"):
                key = getattr(item, "feature")
            if key:
                norm = str(key).strip().lower()
                if norm:
                    normalized.append(norm)
        return normalized

    def _ordered_inputs_used(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        ordered: Dict[str, Any] = {}
        for key in sorted(inputs.keys()):
            value = inputs[key]
            if isinstance(value, list):
                ordered[key] = list(value)
            elif isinstance(value, dict):
                ordered[key] = {k: value[k] for k in sorted(value.keys())}
            else:
                ordered[key] = value
        return ordered

    @staticmethod
    def _clamp(value: float, min_value: float = 0.0, max_value: float = 10.0) -> float:
        return max(min_value, min(max_value, value))


__all__ = ["SceneEvaluatorV1"]
