from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from ..schemas.scene_evaluator import DimensionScore, SceneEvaluationResult


class SceneEvaluatorService:
    """
    Deterministic, rule-based Scene Evaluator aligned with NS-EVAL-001.
    Consumes CE/TOON signals when available and falls back to text-only heuristics in degraded mode.
    """

    def __init__(self) -> None:
        self.hook_keywords = {
            "mystery",
            "sudden",
            "secret",
            "shadow",
            "blood",
            "threat",
            "whisper",
            "storm",
            "lightning",
            "gunshot",
            "危机",
        }
        self.conflict_keywords = {
            "fight",
            "battle",
            "attack",
            "kill",
            "argue",
            "vs",
            "versus",
            "threat",
            "chase",
            "gun",
            "sword",
            "duel",
            "enemy",
            "wound",
            "rage",
            "betray",
            "pressure",
            "敌",
            "杀",
            "战",
            "冲突",
        }
        self.positive_words = {
            "hope",
            "calm",
            "smile",
            "gentle",
            "warm",
            "relief",
            "peace",
            "joy",
            "love",
            "安心",
            "平静",
            "温柔",
        }
        self.negative_words = {
            "fear",
            "blood",
            "cold",
            "cry",
            "angry",
            "alone",
            "wound",
            "dead",
            "die",
            "kill",
            "hate",
            "panic",
            "rage",
            "pain",
            "绝望",
            "愤怒",
            "恐惧",
            "痛",
        }

    def evaluate_scene(
        self,
        *,
        scene_text: str,
        ce_summary: Optional[str] = None,
        ce_signals: Optional[Sequence[str]] = None,
        pattern_features: Optional[Sequence[Any]] = None,
        beats: Optional[Sequence[Dict[str, Any]]] = None,
        emotional_valence: Optional[Dict[str, Any]] = None,
        scene_type: Optional[str] = None,
    ) -> SceneEvaluationResult:
        text = scene_text or ""
        ce_features = self._normalize_features(ce_signals)
        feature_signals = self._normalize_features(pattern_features)
        metrics = self._analyze_text(text)

        has_ce = bool(ce_summary or ce_features)
        has_toon = bool(beats) or bool(emotional_valence)
        mode = "full" if has_ce and has_toon else "degraded"
        warnings: List[str] = []
        if not has_ce:
            warnings.append("missing_ce_signals")
        if not has_toon:
            warnings.append("missing_toon_signals")
        if metrics["word_count"] < 30:
            warnings.append("short_scene_text")

        hook_score, hook_rationale, hook_evidence = self._score_hook(metrics, ce_features, feature_signals)
        pacing_score, pacing_rationale, pacing_evidence = self._score_pacing(metrics, ce_features, feature_signals)
        conflict_score, conflict_rationale, conflict_evidence = self._score_conflict(
            text, ce_features, feature_signals, beats
        )
        emotion_score, emotion_rationale, emotion_evidence = self._score_emotion(
            text, emotional_valence, metrics
        )
        clarity_score, clarity_rationale, clarity_evidence = self._score_clarity(metrics, has_toon)

        overall = round(
            self._clamp((hook_score + pacing_score + conflict_score + emotion_score + clarity_score) / 5 * 10, 0, 100),
            2,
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
            "ce_signals": ce_features,
            "pattern_features": feature_signals,
            "beat_count": len(list(beats or [])),
            "emotional_valence": emotional_valence or {},
            "scene_type": scene_type,
            "ce_summary_present": bool(ce_summary),
        }

        return SceneEvaluationResult(
            overall_score=overall,
            scene_scores=scene_scores,
            mode=mode,
            warnings=warnings,
            inputs_used=inputs_used,
            rubric_refs=["scene_evaluator_spec_v1"],
        )

    # ------------------------------------------------------------------
    # Internal scoring helpers
    # ------------------------------------------------------------------
    def _score_hook(
        self, metrics: Dict[str, Any], ce_features: List[str], pattern_features: List[str]
    ) -> Tuple[float, str, List[str]]:
        score = 3.5
        rationale: List[str] = []
        evidence: List[str] = []
        first_len = metrics["first_sentence_words"]
        if first_len:
            if 6 <= first_len <= 18:
                score += 3.0
                rationale.append("opening sentence is concise and focused")
            elif first_len <= 28:
                score += 2.0
                rationale.append("opening sentence sets the scene quickly")
            else:
                score += 0.8
                rationale.append("opening sentence is long, reducing snap")
        else:
            rationale.append("no clear opening sentence detected")

        if metrics["has_question"]:
            score += 1.0
            evidence.append("question in opening")
        if metrics["has_exclaim"]:
            score += 0.6
            evidence.append("exclamation in opening")

        keyword_hits = self._keyword_hits(metrics["first_block_text"], self.hook_keywords)
        if keyword_hits:
            boost = min(2.0, 0.5 * keyword_hits)
            score += boost
            evidence.append(f"hook keywords x{keyword_hits}")

        if "hook" in ce_features or "hook" in pattern_features:
            score += 1.4
            rationale.append("CE/TOON signals emphasize hook")
        elif ce_features:
            score += 0.3
            rationale.append("CE signals present without explicit hook tag")

        if not ce_features:
            score -= 0.4
            rationale.append("no CE hook cues available")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_pacing(
        self, metrics: Dict[str, Any], ce_features: List[str], pattern_features: List[str]
    ) -> Tuple[float, str, List[str]]:
        score = 4.0
        rationale: List[str] = []
        evidence: List[str] = []

        avg_len = metrics["avg_sentence_length"]
        if avg_len <= 12:
            score += 3.2
            rationale.append("sentences are crisp")
        elif avg_len <= 18:
            score += 2.4
            rationale.append("sentences stay tight")
        elif avg_len <= 26:
            score += 1.5
            rationale.append("moderate pacing")
        else:
            score += 0.8
            rationale.append("long sentences slow pacing")

        words_per_paragraph = metrics["words_per_paragraph"]
        if words_per_paragraph < 120:
            score += 1.0
            evidence.append("paragraphs remain compact")
        else:
            score -= 1.0
            rationale.append("dense paragraphs reduce pace")

        if metrics["long_sentence_count"]:
            penalty = min(2.0, 0.4 * metrics["long_sentence_count"])
            score -= penalty
            rationale.append(f"{metrics['long_sentence_count']} long sentences")

        pace_signal_hits = sum(1 for f in ce_features + pattern_features if "pace" in f or "fast" in f or "tight" in f)
        if pace_signal_hits:
            score += min(1.5, 0.6 * pace_signal_hits)
            evidence.append("pacing signals from CE/TOON")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_conflict(
        self,
        text: str,
        ce_features: List[str],
        pattern_features: List[str],
        beats: Optional[Sequence[Dict[str, Any]]],
    ) -> Tuple[float, str, List[str]]:
        score = 3.0
        rationale: List[str] = []
        evidence: List[str] = []

        keyword_hits = self._keyword_hits(text.lower(), self.conflict_keywords)
        if keyword_hits:
            score += min(4.0, 0.7 * keyword_hits)
            evidence.append(f"conflict keywords x{keyword_hits}")
        else:
            rationale.append("no explicit conflict terms detected")

        signal_hits = sum(
            1 for f in ce_features + pattern_features if "conflict" in f or "clash" in f or "rival" in f or "duel" in f
        )
        if signal_hits:
            score += min(3.5, 1.0 * signal_hits)
            evidence.append("conflict features from CE/TOON")

        if beats:
            score += 0.8
            rationale.append("TOON beats present to anchor conflict")

        if not keyword_hits and not signal_hits:
            score -= 0.8

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_emotion(
        self,
        text: str,
        emotional_valence: Optional[Dict[str, Any]],
        metrics: Dict[str, Any],
    ) -> Tuple[float, str, List[str]]:
        score = 4.5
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
            shape = str(emotional_valence.get("shape") or emotional_valence.get("trajectory") or "").lower()
            expected = self._expected_curve_direction(shape)
            if expected == 0:
                rationale.append("no explicit emotional curve target")
            elif expected > 0 and end_valence >= start_valence:
                score += 1.0
                rationale.append("valence trend matches rise shape")
            elif expected < 0 and end_valence <= start_valence:
                score += 1.0
                rationale.append("valence trend matches fall shape")
            else:
                score -= 0.8
                rationale.append("valence trend diverges from shape")
        elif emotional_valence:
            rationale.append("emotional curve target provided but valence could not be measured")

        if metrics["word_count"] < 40:
            score -= 0.5
            rationale.append("short text limits emotional arc")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    def _score_clarity(self, metrics: Dict[str, Any], has_toon: bool) -> Tuple[float, str, List[str]]:
        score = 6.0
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
            score += 0.5
            rationale.append("repetitive wording")

        if metrics["long_sentence_count"]:
            penalty = min(2.5, 0.5 * metrics["long_sentence_count"])
            score -= penalty
            rationale.append(f"long sentences x{metrics['long_sentence_count']}")
        if metrics["short_sentence_count"] >= 2:
            score += 0.6
            rationale.append("mix of shorter sentences aids readability")

        if metrics["word_count"] < 40:
            score -= 0.8
            rationale.append("very short text reduces coherence checks")

        if has_toon:
            score += 0.4
            evidence.append("TOON/context structure available")

        final = round(self._clamp(score), 2)
        return final, "; ".join(rationale), evidence

    # ------------------------------------------------------------------
    # Text analysis helpers
    # ------------------------------------------------------------------
    def _analyze_text(self, text: str) -> Dict[str, Any]:
        clean = text or ""
        words = re.findall(r"[A-Za-z0-9']+|[\u4e00-\u9fff]+", clean.lower())
        sentences = [s.strip() for s in re.split(r"[.!?！？。;；]+", clean) if s.strip()]
        paragraphs = [p.strip() for p in clean.split("\n") if p.strip()]

        word_count = len(words)
        sentence_count = max(1, len(sentences))
        avg_sentence_length = word_count / sentence_count if sentence_count else float(word_count)
        long_sentence_count = sum(1 for s in sentences if len(s.split()) > 30)
        short_sentence_count = sum(1 for s in sentences if 1 < len(s.split()) <= 6)
        words_per_paragraph = word_count / max(1, len(paragraphs) or 1)

        first_sentence = sentences[0] if sentences else ""
        first_sentence_words = len(re.findall(r"[A-Za-z0-9']+|[\u4e00-\u9fff]+", first_sentence))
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
        tokens = re.findall(r"[A-Za-z0-9']+|[\u4e00-\u9fff]+", text.lower())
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

    def _keyword_hits(self, text: str, keywords: Iterable[str]) -> int:
        total = 0
        for kw in keywords:
            if not kw:
                continue
            count = text.count(kw)
            total += count
        return total

    def _normalize_features(self, raw: Optional[Sequence[Any]]) -> List[str]:
        if not raw:
            return []
        features: List[str] = []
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
                    features.append(norm)
        return features

    @staticmethod
    def _clamp(value: float, min_value: float = 0.0, max_value: float = 10.0) -> float:
        return max(min_value, min(max_value, value))


__all__ = ["SceneEvaluatorService"]
