from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import logging
from typing import Any, Dict, List, Optional, Sequence

from ...schemas.rag import RagSearchDebug, RagSearchHit
from ...schemas.rag_author import AuthorRagHit, RagAuthorSceneV2Request, RagAuthorSceneV2Response
from ...schemas.story_engine import (
    MergedContext,
    OrchestratorContext,
    PatternFeatureSignal,
    StoryEngineGenerationSettings,
    StoryEngineMeta,
    StoryEnginePayloadV3,
    TemplateContext,
    WorldbookContext,
    WorldbookContextEntity,
)
from ...schemas.worldbook import WorldbookContextResponse
from ..rag.author_orchestrator_v2 import AuthorOrchestratorV2Service

logger = logging.getLogger(__name__)


@dataclass
class AutoRagResult:
    scene_request: RagAuthorSceneV2Request
    response: RagAuthorSceneV2Response
    auto_rag_trace: Dict[str, Any]
    ce_signals: List[str]
    ce_metadata: Optional[Dict[str, Any]] = None


class StoryAutoRagService:
    """
    StoryEngine-side Auto-RAG helper that derives AuthorSceneRequest, calls orchestrator v2,
    and assembles payload v3 context blocks.
    """

    def __init__(self, orchestrator: Optional[AuthorOrchestratorV2Service] = None) -> None:
        self.orchestrator = orchestrator or AuthorOrchestratorV2Service()

    async def run(self, *, chapter_request: Any, world_context: Optional[WorldbookContextResponse]) -> AutoRagResult:
        scene_request = self._derive_scene_request(chapter_request=chapter_request, world_context=world_context)
        ce_signals = self._extract_ce_signals(chapter_request.meta if hasattr(chapter_request, "meta") else None)
        ce_metadata = self._extract_ce_metadata(chapter_request.meta if hasattr(chapter_request, "meta") else None)
        try:
            response = await self.orchestrator.run_scene(scene_request)
        except Exception as exc:  # pragma: no cover - defensive fallback
            logger.warning("Auto-RAG orchestrator v2 failed: %s", exc)
            response = RagAuthorSceneV2Response(
                project_id=scene_request.project_id,
                novel_id=scene_request.novel_id,
                chapter_id=scene_request.chapter_id,
                scene_type=scene_request.scene_type,
                template=None,
                pattern_features=list(scene_request.pattern_features or []),
                hits=[],
                query_plan=[],
                groups=[],
                ce_metadata=ce_metadata,
            )
        trace = self._build_trace(scene_request=scene_request, response=response, ce_signals=ce_signals)
        return AutoRagResult(
            scene_request=scene_request,
            response=response,
            auto_rag_trace=trace,
            ce_signals=ce_signals,
            ce_metadata=ce_metadata,
        )

    def build_payload_v3(
        self,
        *,
        meta: StoryEngineMeta,
        merged_context: Optional[MergedContext],
        merged_context_text: Optional[str],
        generation_settings: StoryEngineGenerationSettings,
        auto_rag: AutoRagResult,
        world_context: Optional[WorldbookContextResponse] = None,
    ) -> StoryEnginePayloadV3:
        # NOTE: pure builder; caller controls request-scope caching
        template_context = self._normalize_template(auto_rag.response.template)
        pattern_feature_context = self._build_pattern_feature_context(
            ce_signals=auto_rag.ce_signals,
            template_context=template_context,
        )
        orchestrator_context = OrchestratorContext(
            rag_hits=auto_rag.response.hits or [],
            query_plan=auto_rag.response.query_plan or [],
            template_candidates=[template_context] if template_context else [],
            groups=auto_rag.response.groups or [],
            auto_rag_trace=auto_rag.auto_rag_trace,
            merged_context_summary=self._summarize_merged_context(merged_context, merged_context_text),
            ce_metadata=auto_rag.ce_metadata,
        )
        worldbook_context = self._build_worldbook_context(
            world_context=world_context,
            merged_context=merged_context,
        )
        return StoryEnginePayloadV3(
            meta=meta,
            scene_type=auto_rag.scene_request.scene_type,
            template_context=template_context,
            worldbook_context=worldbook_context,
            toon_scene_structure=self._build_toon_scene_structure(template_context),
            pattern_feature_context=pattern_feature_context,
            orchestrator_context=orchestrator_context,
            evaluator_context={},
            merged_context=merged_context,
            merged_context_text=merged_context_text,
            generation_settings=generation_settings,
        )

    def to_rag_hits(self, hits: Optional[Sequence[AuthorRagHit]]) -> List[RagSearchHit]:
        rag_hits: List[RagSearchHit] = []
        for idx, hit in enumerate(hits or []):
            rag_hits.append(
                RagSearchHit(
                    doc_id=hit.doc_id,
                    chunk_id=hit.chunk_id,
                    chunk_index=hit.chunk_index,
                    content=hit.content,
                    vector_score=hit.vector_score,
                    keyword_score=hit.keyword_score,
                    hybrid_score=hit.hybrid_score,
                    rank=idx + 1,
                    metadata=hit.metadata,
                    project_id=None,
                    novel_id=None,
                )
            )
        return rag_hits

    def build_rag_debug(self, *, scene_request: RagAuthorSceneV2Request, hits: Sequence[AuthorRagHit]) -> RagSearchDebug:
        return RagSearchDebug(
            backend="author_orchestrator_v2",
            query=scene_request.scene_type or scene_request.outline_node_brief,
            top_k=scene_request.per_query_top_k,
            hit_count=len(list(hits)),
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _derive_scene_request(
        self, *, chapter_request: Any, world_context: Optional[WorldbookContextResponse]
    ) -> RagAuthorSceneV2Request:
        meta = chapter_request.meta if hasattr(chapter_request, "meta") and isinstance(chapter_request.meta, dict) else {}
        scene_type = (
            meta.get("scene_type")
            or meta.get("template_scene_type")
            or (meta.get("scene") or {}).get("type")
            or meta.get("outline_scene_type")
        )
        outline_brief = chapter_request.chapter_brief or meta.get("outline_node_brief") or meta.get("chapter_brief")
        pattern_features = self._extract_ce_signals(meta)
        focus_characters = self._extract_focus_characters(meta, world_context)
        world_tags = self._extract_world_tags(meta)
        tone = (chapter_request.style_prefs.tone if getattr(chapter_request, "style_prefs", None) else None) or meta.get("tone")
        stakes_level = meta.get("stakes_level")
        max_results = max(int(getattr(chapter_request, "rag_top_k", 12) or 12), 1)
        per_query_top_k = max(int(meta.get("per_query_top_k") or getattr(chapter_request, "rag_top_k", 12) or 12), 1)
        min_score = float(meta.get("rag_min_score") or 0.0)

        return RagAuthorSceneV2Request(
            project_id=getattr(chapter_request, "project_id", None) or "unknown",
            novel_id=getattr(chapter_request, "novel_id", None),
            chapter_id=getattr(chapter_request, "chapter_id", None),
            scene_type=scene_type,
            tone=tone,
            stakes_level=stakes_level,
            outline_node_brief=outline_brief,
            focus_characters=focus_characters,
            world_tags=world_tags,
            pattern_features=pattern_features,
            ce_metadata=meta.get("ce_metadata"),
            max_results=max_results,
            per_query_top_k=per_query_top_k,
            min_score=min_score,
        )

    def _extract_focus_characters(
        self, meta: Dict[str, Any], world_context: Optional[WorldbookContextResponse]
    ) -> List[str]:
        focus: List[str] = []
        raw_focus = meta.get("focus_characters") or meta.get("characters")
        if isinstance(raw_focus, list):
            for item in raw_focus:
                if isinstance(item, dict):
                    value = item.get("name") or item.get("id") or item.get("character_id")
                    if value:
                        focus.append(str(value))
                elif item is not None:
                    focus.append(str(item))
        if not focus and world_context and getattr(world_context, "characters", None):
            focus.extend([c.name for c in world_context.characters[:2] if c and getattr(c, "name", None)])
        return [f for f in focus if isinstance(f, str) and f.strip()]

    def _extract_world_tags(self, meta: Dict[str, Any]) -> List[str]:
        raw_tags = meta.get("world_tags") or []
        tags: List[str] = []
        if isinstance(raw_tags, list):
            for item in raw_tags:
                if isinstance(item, str) and item.strip():
                    tags.append(item.strip())
        return tags

    def _extract_ce_signals(self, meta: Optional[Dict[str, Any]]) -> List[str]:
        if not isinstance(meta, dict):
            return []
        signals_raw = meta.get("ce_signals") or meta.get("pattern_features") or []
        signals: List[str] = []
        if isinstance(signals_raw, list):
            for sig in signals_raw:
                if isinstance(sig, str) and sig.strip():
                    signals.append(sig.strip())
                elif isinstance(sig, dict):
                    feature = sig.get("feature") or sig.get("name")
                    if feature:
                        signals.append(str(feature))
        return signals

    def _extract_ce_metadata(self, meta: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if not isinstance(meta, dict):
            return None
        ce_meta = meta.get("ce_metadata") or meta.get("ce_signals_meta")
        return ce_meta if isinstance(ce_meta, dict) else None

    def _build_trace(
        self, *, scene_request: RagAuthorSceneV2Request, response: RagAuthorSceneV2Response, ce_signals: Sequence[str]
    ) -> Dict[str, Any]:
        template_id = response.template.template_id if response.template else None
        return {
            "trigger_reason": "pre_generation",
            "scene_type": scene_request.scene_type,
            "pattern_features": list(ce_signals),
            "focus_characters": list(scene_request.focus_characters or []),
            "selected_template_id": template_id,
            "hit_count": len(response.hits or []),
            "timestamp": datetime.utcnow().isoformat(),
            "orchestrator_version": "v2",
        }

    def _normalize_template(self, template: Optional[Any]) -> Optional[TemplateContext]:
        if template is None:
            return None
        if isinstance(template, TemplateContext):
            return template
        if hasattr(template, "model_dump"):
            data = template.model_dump()
        elif isinstance(template, dict):
            data = template
        else:
            return None
        return TemplateContext(**data)

    def _build_pattern_feature_context(
        self, *, ce_signals: Sequence[str], template_context: Optional[TemplateContext]
    ) -> List[PatternFeatureSignal]:
        features: List[PatternFeatureSignal] = []
        seen: set[str] = set()

        for sig in ce_signals:
            key = str(sig).strip()
            if not key or key in seen:
                continue
            features.append(PatternFeatureSignal(feature=key, source="ce"))
            seen.add(key)

        if template_context:
            for raw in template_context.pattern_features or []:
                key = self._coerce_feature_key(raw)
                if not key or key in seen:
                    continue
                beat_index = raw.get("beat_index") if isinstance(raw, dict) else None
                weight = raw.get("weight") if isinstance(raw, dict) else None
                metadata = raw if isinstance(raw, dict) else None
                source = None
                if isinstance(raw, dict):
                    source = raw.get("source") or raw.get("origin") or None
                features.append(
                    PatternFeatureSignal(
                        feature=key,
                        source=source or "template",
                        beat_index=beat_index,
                        weight=weight,
                        metadata=metadata,
                    )
                )
                seen.add(key)
        return features

    def _coerce_feature_key(self, raw: Any) -> str:
        if isinstance(raw, dict):
            return str(raw.get("feature") or raw.get("name") or "").strip()
        return str(raw).strip()

    def _summarize_merged_context(
        self, merged_context: Optional[MergedContext], merged_context_text: Optional[str]
    ) -> Optional[str]:
        if merged_context_text:
            summary = merged_context_text.strip()
            return summary[:4000] if len(summary) > 4000 else summary
        if merged_context and merged_context.meta:
            return str(merged_context.meta)
        return None

    def _build_worldbook_context(
        self, *, world_context: Optional[WorldbookContextResponse], merged_context: Optional[MergedContext]
    ) -> Optional[WorldbookContext]:
        entities: List[WorldbookContextEntity] = []
        seen: set[str] = set()

        def _add_entity(entity_id: Any, name: Any, entity_type: Any, summary: Any, tags: Any) -> None:
            if not entity_id:
                return
            key = str(entity_id)
            if key in seen:
                return
            entities.append(
                WorldbookContextEntity(
                    id=key,
                    name=str(name) if name is not None else None,
                    entity_type=str(entity_type) if entity_type is not None else None,
                    summary=str(summary) if summary is not None else None,
                    tags=[str(tag) for tag in tags] if isinstance(tags, list) else [],
                )
            )
            seen.add(key)

        if merged_context and merged_context.worldbook:
            for block in merged_context.worldbook:
                _add_entity(block.id, block.name, block.entity_type, block.summary, block.tags)

        if world_context:
            for brief in getattr(world_context, "world_entities", []) or []:
                _add_entity(brief.id, brief.name, getattr(brief, "type", None), brief.summary, brief.tags)
            for brief in getattr(world_context, "characters", []) or []:
                _add_entity(brief.id, brief.name, getattr(brief, "type", None), brief.summary, brief.tags)
            for brief in getattr(world_context, "items", []) or []:
                _add_entity(brief.id, brief.name, getattr(brief, "type", None), brief.summary, brief.tags)
            for brief in getattr(world_context, "events", []) or []:
                _add_entity(brief.id, brief.name, getattr(brief, "type", None), brief.summary, brief.tags)

        template_tags = []
        for ent in entities:
            template_tags.extend(ent.tags or [])
        template_tags = sorted({tag for tag in template_tags if tag})

        if not entities and not template_tags:
            return WorldbookContext(scope="scene")

        return WorldbookContext(
            entities=entities,
            relation_graph=[],
            template_tags=template_tags,
            hints=None,
            selection_reason="worldbook_context_snapshot",
            source_refs=[],
            budget=None,
            scope="scene",
        )

    def _build_toon_scene_structure(self, template_context: Optional[TemplateContext]) -> Optional[Dict[str, Any]]:
        if not template_context:
            return None
        return {
            "template_id": template_context.template_id,
            "scene_type": template_context.scene_type,
            "beats": template_context.beats,
        }


__all__ = ["StoryAutoRagService", "AutoRagResult"]
