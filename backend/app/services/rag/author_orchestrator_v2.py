from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Sequence

from ...schemas.rag_author import (
    AuthorRagHit,
    AuthorSceneRagResult,
    AuthorSceneRequest,
    AuthorTemplateBlock,
    RagAuthorSceneV2Request,
    RagAuthorSceneV2Response,
)
from ..rag_engine_service import RagEngineService, get_default_rag_engine
from .author_orchestrator_service import AuthorRagOrchestratorService

logger = logging.getLogger(__name__)


class TemplateLibraryClient:
    """Interface for fetching templates from Template Library (NS-RAG-041)."""

    async def fetch_templates(
        self, *, scene_type: Optional[str], pattern_features: Optional[Sequence[str]] = None
    ) -> List[AuthorTemplateBlock]:
        raise NotImplementedError


class InMemoryTemplateLibrary(TemplateLibraryClient):
    """Minimal, overrideable Template Library client for local/testing use."""

    def __init__(self, templates: Optional[Sequence[AuthorTemplateBlock]] = None) -> None:
        self.templates = list(templates or [])

    async def fetch_templates(
        self, *, scene_type: Optional[str], pattern_features: Optional[Sequence[str]] = None
    ) -> List[AuthorTemplateBlock]:
        if not self.templates:
            return []
        filtered = [tpl for tpl in self.templates if scene_type and tpl.scene_type == scene_type]
        return filtered or list(self.templates)


class AuthorOrchestratorV2Service:
    """
    Template-aware author orchestrator: fetches Template Library candidates and merges hybrid RAG hits.
    """

    def __init__(
        self,
        rag_engine: Optional[RagEngineService] = None,
        rag_orchestrator: Optional[AuthorRagOrchestratorService] = None,
        template_library: Optional[TemplateLibraryClient] = None,
    ) -> None:
        inferred_rag_engine = rag_engine or getattr(rag_orchestrator, "rag_engine", None)
        self.rag_engine = inferred_rag_engine or get_default_rag_engine()
        self.rag_orchestrator = rag_orchestrator or AuthorRagOrchestratorService(self.rag_engine)
        self.template_library = template_library or InMemoryTemplateLibrary()

    async def run_scene(self, payload: RagAuthorSceneV2Request) -> RagAuthorSceneV2Response:
        template = await self._select_template(payload)
        rag_request = self._to_v1_request(payload)
        rag_result = await self.rag_orchestrator.run_scene(rag_request)
        hits = self._trim_hits(rag_result, max_hits=payload.max_results)

        return RagAuthorSceneV2Response(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            template=template,
            pattern_features=list(payload.pattern_features or []),
            hits=hits,
            query_plan=rag_result.query_plan,
            groups=rag_result.groups,
            ce_metadata=payload.ce_metadata,
        )

    async def _select_template(self, payload: RagAuthorSceneV2Request) -> AuthorTemplateBlock:
        library_candidates = await self._fetch_templates_from_library(payload)
        if library_candidates:
            template = library_candidates[0]
            return self._merge_ce_features(template, payload.pattern_features)
        return self._build_fallback_template(payload)

    async def _fetch_templates_from_library(self, payload: RagAuthorSceneV2Request) -> List[AuthorTemplateBlock]:
        try:
            return await self.template_library.fetch_templates(
                scene_type=payload.scene_type, pattern_features=payload.pattern_features
            )
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("Template Library lookup failed: %s", exc)
            return []

    def _merge_ce_features(self, template: AuthorTemplateBlock, features: Sequence[str]) -> AuthorTemplateBlock:
        if not features:
            return template
        merged = list(template.pattern_features or [])
        existing = {self._feature_key(f) for f in merged}
        for feat in features:
            key = str(feat).strip()
            if not key or key in existing:
                continue
            merged.append({"feature": key, "source": "ce"})
            existing.add(key)
        template.pattern_features = merged
        return template

    def _feature_key(self, feature_obj: Any) -> str:
        if isinstance(feature_obj, dict):
            return str(feature_obj.get("feature") or feature_obj.get("name") or "").strip()
        return str(feature_obj).strip()

    def _build_fallback_template(self, payload: RagAuthorSceneV2Request) -> AuthorTemplateBlock:
        beats = [
            {
                "index": 1,
                "label": payload.scene_type or "scene",
                "intent": payload.outline_node_brief or "Placeholder beat from orchestrator",
            }
        ]
        valence: Dict[str, Any] = {"shape": "flat"}
        if payload.tone:
            valence["tone"] = payload.tone
        pattern_features = [{"feature": f, "source": "ce"} for f in payload.pattern_features]
        return AuthorTemplateBlock(
            template_id=f"fallback-{payload.scene_type or 'scene'}",
            scene_type=payload.scene_type,
            beats=beats,
            emotional_valence=valence,
            pattern_features=pattern_features,
            source_refs=[],
            quality_score=None,
            selection_reason="fallback_template",
        )

    def _to_v1_request(self, payload: RagAuthorSceneV2Request) -> AuthorSceneRequest:
        return AuthorSceneRequest(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            tone=payload.tone,
            stakes_level=payload.stakes_level,
            outline_node_brief=payload.outline_node_brief,
            focus_characters=payload.focus_characters,
            world_tags=payload.world_tags,
            max_results=payload.max_results,
            per_query_top_k=payload.per_query_top_k,
            min_score=payload.min_score,
        )

    def _trim_hits(self, rag_result: AuthorSceneRagResult, max_hits: int) -> List[AuthorRagHit]:
        hits = rag_result.raw_hits or []
        limit = max(max_hits, 0)
        return hits[:limit] if limit else hits


__all__ = [
    "AuthorOrchestratorV2Service",
    "TemplateLibraryClient",
    "InMemoryTemplateLibrary",
]
