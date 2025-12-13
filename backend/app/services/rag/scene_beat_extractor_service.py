from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .embedding_service import EmbeddingService

ALLOWED_TAXONOMY = (
    "setup",
    "escalation",
    "midpoint/turn",
    "crisis/drop",
    "payoff/resolution",
)


@dataclass
class SceneSegment:
    segment_id: str
    text: str
    offset: int
    source_refs: List[Dict[str, Any]] = field(default_factory=list)
    embedding: Optional[List[float]] = None
    cluster_id: Optional[str] = None


@dataclass
class SegmentSignals:
    position_ratio: float
    tension: float
    keyword_hits: Dict[str, int]
    length: int


@dataclass
class SceneBeat:
    beat_id: str
    taxonomy: str
    summary: str
    intent: str
    outcome: Optional[str]
    offsets: Dict[str, int]
    source_refs: List[Dict[str, Any]]
    confidence: float
    ce_signals: List[str] = field(default_factory=list)
    pattern_refs: List[str] = field(default_factory=list)
    gate: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "beat_id": self.beat_id,
            "taxonomy": self.taxonomy,
            "summary": self.summary,
            "intent": self.intent,
            "outcome": self.outcome,
            "offsets": self.offsets,
            "source_refs": self.source_refs,
            "confidence": self.confidence,
            "ce_signals": self.ce_signals,
            "pattern_refs": self.pattern_refs,
            "gate": self.gate,
        }


@dataclass
class GateState:
    embedding_valid: bool
    signal_sufficient: bool
    beat_confident: bool
    reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "embedding_valid": self.embedding_valid,
            "signal_sufficient": self.signal_sufficient,
            "beat_confident": self.beat_confident,
            "reasons": self.reasons,
        }


@dataclass
class SceneBeatsResult:
    beats: List[SceneBeat]
    turns: List[Dict[str, Any]]
    tension_segments: List[Dict[str, Any]]
    gates: GateState
    mode: str = "normal"
    scene_type: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scene_type": self.scene_type,
            "mode": self.mode,
            "gates": self.gates.to_dict(),
            "beats": [b.to_dict() for b in self.beats],
            "turns": list(self.turns),
            "tension_segments": list(self.tension_segments),
        }


class SceneBeatExtractorService:
    """
    Deterministic, rule-based Scene Beat Extractor (NS-RAG-043).

    The extractor keeps Pattern Miner artifacts intact, prefers reusing given embeddings,
    and emits TOON-compatible beat metadata with gate states for Template Builder v2.
    """

    keyword_map: Dict[str, Tuple[str, ...]] = {
        "setup": ("introduce", "arrive", "plan", "background", "prepare", "calm"),
        "escalation": ("argue", "threat", "pressure", "chase", "mount", "accelerate", "tension"),
        "midpoint/turn": ("however", "but", "until", "twist", "reveal", "shift", "unexpected"),
        "crisis/drop": ("fail", "loss", "collapse", "betray", "wound", "lowest", "panic"),
        "payoff/resolution": ("resolve", "escape", "win", "accept", "peace", "closure", "reward", "result"),
    }

    def __init__(
        self,
        *,
        embedding_service: Optional[EmbeddingService] = None,
    ) -> None:
        self.embedding_service = embedding_service or EmbeddingService()

    async def extract(
        self,
        *,
        scene_text: str,
        segments: Optional[Sequence[SceneSegment]] = None,
        pattern_payload: Optional[Dict[str, Any]] = None,
        ce_signals: Optional[Dict[str, Any]] = None,
        scene_type: Optional[str] = None,
    ) -> SceneBeatsResult:
        normalized_segments = self._normalize_segments(
            scene_text=scene_text,
            segments=segments,
            pattern_payload=pattern_payload,
        )
        embedding_valid = await self._ensure_embeddings(normalized_segments)

        ce_payload = ce_signals or {}
        signals = self._assemble_signals(
            segments=normalized_segments,
            ce_signals=ce_payload,
        )
        beats, beat_confident = self._detect_beats(
            segments=normalized_segments,
            signals=signals,
            ce_signals=ce_payload,
            pattern_payload=pattern_payload or {},
        )
        turns = self._build_turns(beats)
        tension_segments = self._build_tension_segments(normalized_segments, signals)

        peak_tension = max((s.tension for s in signals), default=0.0)
        avg_tension = sum(s.tension for s in signals) / max(len(signals), 1)
        ce_present = bool(ce_payload)
        signal_sufficient = len(normalized_segments) >= 3 and (
            peak_tension >= 0.1 or avg_tension >= 0.06 or ce_present
        )
        reasons: List[str] = []
        if not embedding_valid:
            reasons.append("embedding_coverage_below_90_pct")
        if not signal_sufficient:
            reasons.append("insufficient_signal_or_segments")
        if ce_signals is None:
            reasons.append("ce_signals_missing")

        mode = "degraded" if reasons else "normal"
        gates = GateState(
            embedding_valid=embedding_valid,
            signal_sufficient=signal_sufficient,
            beat_confident=beat_confident,
            reasons=reasons,
        )

        return SceneBeatsResult(
            beats=beats,
            turns=turns,
            tension_segments=tension_segments,
            gates=gates,
            mode=mode,
            scene_type=pattern_payload.get("scene_type") if pattern_payload else scene_type,
        )

    def _normalize_segments(
        self,
        *,
        scene_text: str,
        segments: Optional[Sequence[SceneSegment]] = None,
        pattern_payload: Optional[Dict[str, Any]] = None,
    ) -> List[SceneSegment]:
        if segments:
            return [self._coerce_segment(seg, idx) for idx, seg in enumerate(segments)]

        from_pattern = (pattern_payload or {}).get("segments") or []
        if from_pattern:
            coerced = [self._coerce_segment(seg, idx) for idx, seg in enumerate(from_pattern)]
            return coerced

        raw_segments = self._split_scene_text(scene_text)
        normalized: List[SceneSegment] = []
        cursor = 0
        for idx, text in enumerate(raw_segments):
            start = scene_text.find(text, cursor)
            if start < 0:
                start = cursor
            normalized.append(
                SceneSegment(
                    segment_id=f"seg-{idx}",
                    text=text,
                    offset=start,
                    source_refs=[{"segment_index": idx}],
                )
            )
            cursor = start + len(text)
        return normalized

    def _coerce_segment(self, segment: Any, index: int) -> SceneSegment:
        if isinstance(segment, SceneSegment):
            return segment
        seg_id = getattr(segment, "segment_id", None) or getattr(segment, "id", None) or f"seg-{index}"
        text = getattr(segment, "text", None) or ""
        offset = getattr(segment, "offset", None)
        if offset is None:
            offset = 0
        source_refs = getattr(segment, "source_refs", None) or getattr(segment, "source", None) or []
        if isinstance(source_refs, dict):
            source_refs = [source_refs]
        cluster_id = getattr(segment, "cluster_id", None) or getattr(segment, "cluster", None)
        embedding = getattr(segment, "embedding", None) or getattr(segment, "vector", None)
        return SceneSegment(
            segment_id=str(seg_id),
            text=str(text),
            offset=int(offset),
            source_refs=list(source_refs) if isinstance(source_refs, list) else [],
            embedding=list(embedding) if embedding else None,
            cluster_id=str(cluster_id) if cluster_id is not None else None,
        )

    def _split_scene_text(self, text: str) -> List[str]:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        if len(paragraphs) >= 2:
            return paragraphs
        sentences = [s.strip() for s in re.split(r"(?<=[。！？.!?])\s+", text) if s.strip()]
        if sentences:
            return sentences
        return [text.strip()] if text.strip() else []

    async def _ensure_embeddings(self, segments: List[SceneSegment]) -> bool:
        missing_indices = [idx for idx, seg in enumerate(segments) if not self._embedding_is_valid(seg.embedding)]
        if missing_indices:
            texts = [segments[i].text for i in missing_indices]
            embed_result = await self.embedding_service.embed_texts(texts)
            embeds = getattr(embed_result, "embeddings", embed_result)
            for offset, idx in enumerate(missing_indices):
                segments[idx].embedding = embeds[offset] if offset < len(embeds) else []
        valid = sum(1 for seg in segments if self._embedding_is_valid(seg.embedding))
        return len(segments) == 0 or valid / len(segments) >= 0.9

    def _embedding_is_valid(self, embedding: Optional[List[float]]) -> bool:
        if not embedding:
            return False
        if any(math.isnan(x) for x in embedding):
            return False
        return any(abs(x) > 1e-9 for x in embedding)

    def _assemble_signals(
        self,
        *,
        segments: Sequence[SceneSegment],
        ce_signals: Dict[str, Any],
    ) -> List[SegmentSignals]:
        total_length = sum(len(seg.text) for seg in segments) or 1
        signals: List[SegmentSignals] = []
        for seg in segments:
            position_ratio = max(min(seg.offset / total_length, 1.0), 0.0)
            keyword_hits = self._count_keywords(seg.text.lower())
            tension = self._tension_score(seg.text, keyword_hits)
            signals.append(
                SegmentSignals(
                    position_ratio=position_ratio,
                    tension=tension,
                    keyword_hits=keyword_hits,
                    length=len(seg.text),
                )
            )
        return signals

    def _count_keywords(self, text: str) -> Dict[str, int]:
        hits: Dict[str, int] = {}
        for label, words in self.keyword_map.items():
            hits[label] = sum(text.count(w) for w in words)
        return hits

    def _tension_score(self, text: str, keyword_hits: Dict[str, int]) -> float:
        excite = text.count("!") * 0.08
        questions = text.count("?") * 0.04
        dialogue = text.count("「") + text.count("」") + text.count('"')
        dialogue_ratio = min(dialogue / max(len(text), 1), 0.2)
        keyword_boost = (
            keyword_hits.get("escalation", 0)
            + keyword_hits.get("crisis/drop", 0)
            + keyword_hits.get("midpoint/turn", 0)
        ) * 0.05
        base = min(len(text) / 400, 1.0) * 0.1
        tension = min(base + excite + questions + dialogue_ratio + keyword_boost, 1.0)
        return round(tension, 4)

    def _detect_beats(
        self,
        *,
        segments: List[SceneSegment],
        signals: Sequence[SegmentSignals],
        ce_signals: Dict[str, Any],
        pattern_payload: Dict[str, Any],
    ) -> Tuple[List[SceneBeat], bool]:
        if not segments:
            return [], False
        beats: List[SceneBeat] = []
        beat_confident = True
        last_index = -1
        for idx, label in enumerate(ALLOWED_TAXONOMY):
            pick, confidence = self._pick_segment_for_label(
                label=label,
                segments=segments,
                signals=signals,
                after_index=last_index,
            )
            if pick is None:
                pick = min(len(segments) - 1, max(last_index, 0))
                confidence = 0.0
                beat_confident = False
            last_index = pick
            beat = self._build_beat(
                label=label,
                segment=segments[pick],
                signals=signals[pick],
                confidence=confidence,
                index=idx,
                ce_signals=ce_signals,
                pattern_payload=pattern_payload,
            )
            beats.append(beat)
            if confidence < 0.15:
                beat_confident = False
        beats = sorted(beats, key=lambda b: b.offsets.get("start", 0))
        return beats, beat_confident

    def _pick_segment_for_label(
        self,
        *,
        label: str,
        segments: Sequence[SceneSegment],
        signals: Sequence[SegmentSignals],
        after_index: int,
    ) -> Tuple[Optional[int], float]:
        best_index: Optional[int] = None
        best_score = -1.0
        for idx, seg in enumerate(segments):
            if idx < after_index and label != "setup":
                continue
            signal = signals[idx]
            score = self._score_label(label, signal)
            if score > best_score:
                best_score = score
                best_index = idx
        return best_index, max(best_score, 0.0)

    def _score_label(self, label: str, signal: SegmentSignals) -> float:
        position = signal.position_ratio
        keyword_count = signal.keyword_hits.get(label, 0)
        keyword_score = min(keyword_count * 0.2, 0.8)
        if label == "setup":
            base = 1 - position
        elif label == "payoff/resolution":
            base = position
        elif label == "midpoint/turn":
            base = 1 - abs(position - 0.5) * 2
        elif label == "escalation":
            base = 0.6 * position + (1 - abs(position - 0.35))
        else:  # crisis/drop
            base = 0.6 * position + (1 - abs(position - 0.8))
        base = max(min(base, 1.2), 0.0)
        tension_boost = signal.tension * 0.5
        return min(base * 0.5 + keyword_score * 0.35 + tension_boost * 0.15, 1.0)

    def _build_beat(
        self,
        *,
        label: str,
        segment: SceneSegment,
        signals: SegmentSignals,
        confidence: float,
        index: int,
        ce_signals: Dict[str, Any],
        pattern_payload: Dict[str, Any],
    ) -> SceneBeat:
        ce_refs: List[str] = []
        if ce_signals:
            if label == "setup":
                ce_refs = [c.get("id") for c in ce_signals.get("hook", []) if isinstance(c, dict) and c.get("id")]
            else:
                ce_refs = [
                    c.get("id")
                    for key in ("conflict", "pacing")
                    for c in ce_signals.get(key, [])
                    if isinstance(c, dict) and c.get("id")
                ]
        pattern_refs: List[str] = []
        if segment.cluster_id:
            pattern_refs.append(str(segment.cluster_id))
        if pattern_payload.get("pattern_features"):
            pattern_refs.extend([str(f) for f in pattern_payload["pattern_features"] if f])

        offsets = {"start": segment.offset, "end": segment.offset + len(segment.text)}
        summary = self._summarize(segment.text)
        intent = summary.split("。")[0] if "。" in summary else summary
        beat_id = f"beat-{index}"
        gate = {
            "embedding_valid": self._embedding_is_valid(segment.embedding),
            "signal_sufficient": signals.tension > 0.05,
        }
        return SceneBeat(
            beat_id=beat_id,
            taxonomy=label,
            summary=summary,
            intent=intent,
            outcome=None if label != "payoff/resolution" else summary,
            offsets=offsets,
            source_refs=segment.source_refs or [{"segment_id": segment.segment_id}],
            confidence=round(confidence, 3),
            ce_signals=[ref for ref in ce_refs if ref],
            pattern_refs=pattern_refs,
            gate=gate,
        )

    def _summarize(self, text: str, max_len: int = 120) -> str:
        trimmed = re.sub(r"\s+", " ", text.strip())
        if len(trimmed) <= max_len:
            return trimmed
        return trimmed[: max_len - 3] + "..."

    def _build_turns(self, beats: Sequence[SceneBeat]) -> List[Dict[str, Any]]:
        turns: List[Dict[str, Any]] = []
        for prev, curr in zip(beats, beats[1:]):
            delta = round(curr.confidence - prev.confidence, 3)
            turns.append(
                {
                    "from": prev.taxonomy,
                    "to": curr.taxonomy,
                    "offset": curr.offsets.get("start", 0),
                    "confidence_delta": delta,
                }
            )
        return turns

    def _build_tension_segments(
        self,
        segments: Sequence[SceneSegment],
        signals: Sequence[SegmentSignals],
    ) -> List[Dict[str, Any]]:
        tension_segments: List[Dict[str, Any]] = []
        for seg, sig in zip(segments, signals):
            tension_segments.append(
                {
                    "segment_id": seg.segment_id,
                    "offset": seg.offset,
                    "length": sig.length,
                    "tension": round(sig.tension, 3),
                    "taxonomy_hint": self._dominant_label(sig),
                }
            )
        return tension_segments

    def _dominant_label(self, sig: SegmentSignals) -> str:
        best_label = "setup"
        best_score = -1.0
        for label in ALLOWED_TAXONOMY:
            score = self._score_label(label, sig)
            if score > best_score:
                best_score = score
                best_label = label
        return best_label


__all__ = [
    "SceneBeatExtractorService",
    "SceneBeatsResult",
    "SceneBeat",
    "SceneSegment",
    "GateState",
    "ALLOWED_TAXONOMY",
]
