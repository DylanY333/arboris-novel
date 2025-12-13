from __future__ import annotations

import json
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Sequence

from fastapi import HTTPException, status

from ..core.config import settings
from ..models import (
    GlobalArtifact,
    GlobalCharacter,
    GlobalWorldSetting,
    Material,
    NovelProject,
)
from ..repositories.material_repository import MaterialRepository
from ..repositories.resource_library_repository import ResourceLibraryRepository
from ..repositories.resource_plan_repository import ResourcePlanRepository
from ..schemas.resource_plan import ResourcePlanGenerateRequest, ResourcePlanItem, ResourcePlanRead, ResourcePlanTokenStats
from ..services.token_meter_service import TokenMeterService
from .novel_service import NovelService


class ResourceBinderService:
    REQUIRED_BUCKETS = ("cast", "locations", "rules")

    def __init__(self, session):
        self.session = session
        self.novel_service = NovelService(session)
        self.resource_repo = ResourceLibraryRepository(session)
        self.material_repo = MaterialRepository(session)
        self.plan_repo = ResourcePlanRepository(session)
        self.token_meter_service = TokenMeterService(session)

    async def generate_plan(self, user_id: int, payload: ResourcePlanGenerateRequest) -> ResourcePlanRead:
        self._ensure_enabled()
        project = await self.novel_service.ensure_project_owner(payload.project_id, user_id)

        if payload.chapter_id:
            chapter_ids = {chapter.id for chapter in project.chapters}
            if payload.chapter_id not in chapter_ids:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章節不存在或已刪除")

        if not payload.force_refresh:
            existing = await self.plan_repo.get_by_scope(payload.project_id, payload.chapter_id)
            if existing:
                return self._serialize_plan(existing)

        links = await self.resource_repo.get_project_linked_resources(project_id=payload.project_id)
        grouped = await self._hydrate_resources(links)
        materials = await self._load_materials(payload.include_material_ids)

        plan_payload = self._build_plan_payload(project, payload, grouped, materials)
        plan = await self.plan_repo.upsert(
            project_id=payload.project_id,
            chapter_id=payload.chapter_id,
            source="resource_binder",
            **plan_payload,
        )
        await self.session.commit()
        plan_read = self._serialize_plan(plan)
        await self._record_token_usage(
            payload.project_id,
            payload.chapter_id,
            plan_read,
            stage="resource_plan.generate",
        )
        return plan_read

    async def get_plan(self, user_id: int, project_id: str, chapter_id: Optional[int]) -> ResourcePlanRead:
        self._ensure_enabled()
        await self.novel_service.ensure_project_owner(project_id, user_id)
        plan = await self.plan_repo.get_by_scope(project_id, chapter_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="尚未生成資源計畫")
        plan_read = self._serialize_plan(plan)
        await self._record_token_usage(project_id, chapter_id, plan_read, stage="resource_plan.fetch")
        return plan_read

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _ensure_enabled(self) -> None:
        if not settings.enable_resource_binder:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="ResourceBinder 功能未啟用")

    async def _hydrate_resources(self, links) -> Dict[str, List[object]]:
        grouped: Dict[str, List[object]] = {
            "character": [],
            "world_setting": [],
            "event": [],
            "organization": [],
            "artifact": [],
        }
        loaders = {
            "character": self.resource_repo.get_global_character,
            "world_setting": self.resource_repo.get_global_world_setting,
            "event": self.resource_repo.get_global_event,
            "organization": self.resource_repo.get_global_organization,
            "artifact": self.resource_repo.get_global_artifact,
        }
        for link in links:
            loader = loaders.get(link.resource_type)
            if not loader:
                continue
            record = await loader(link.resource_id)
            if record:
                grouped[link.resource_type].append(record)
        return grouped

    async def _load_materials(self, material_ids: Optional[Sequence[int]]) -> List[Material]:
        if not material_ids:
            return []
        materials: List[Material] = []
        for material_id in material_ids:
            material = await self.material_repo.get_material(material_id)
            if material:
                materials.append(material)
        return materials

    def _build_plan_payload(
        self,
        project: NovelProject,
        payload: ResourcePlanGenerateRequest,
        grouped: Dict[str, List[object]],
        materials: List[Material],
    ) -> Dict[str, object]:
        cast_items = self._build_cast(grouped.get("character", []), payload.focus_characters)
        location_items = self._build_locations(grouped.get("world_setting", []), payload.chapter_title)
        props_items = self._build_props(grouped.get("artifact", []), materials)
        rules_items = self._build_rules(grouped.get("world_setting", []), project)
        quotes_items = self._build_quotes(project, payload, materials)

        sections = {
            "cast": cast_items,
            "locations": location_items,
            "props": props_items,
            "rules": rules_items,
            "quotes": quotes_items,
        }
        missing_categories = [bucket for bucket in self.REQUIRED_BUCKETS if not sections.get(bucket)]
        resource_request = None
        if missing_categories:
            resource_request = self._build_resource_request(project, payload, missing_categories)
        evidence = {
            "missing_categories": missing_categories,
            "resource_request": resource_request,
            "generated_at": datetime.utcnow().isoformat(),
            "chapter_title": payload.chapter_title,
        }
        notes = (
            f"Cast:{len(cast_items)} Locations:{len(location_items)} Props:{len(props_items)} "
            f"Rules:{len(rules_items)} Quotes:{len(quotes_items)}"
        )
        return {
            "cast_json": sections["cast"],
            "locations_json": sections["locations"],
            "props_json": sections["props"],
            "rules_json": sections["rules"],
            "quotes_json": sections["quotes"],
            "evidence_json": evidence,
            "notes": notes,
        }

    def _build_cast(
        self,
        characters: Iterable[GlobalCharacter],
        focus_ids: Optional[Sequence[int]],
    ) -> List[dict]:
        if not characters:
            return []
        focus_set = {cid for cid in (focus_ids or []) if cid is not None}
        ordered = sorted(characters, key=lambda char: (0 if char.id in focus_set else 1, char.name or ""))
        items: List[dict] = []
        for character in ordered[:10]:
            summary = character.goals or character.personality or character.identity
            evidence = self._make_evidence(character.background_story or summary)
            item = ResourcePlanItem(
                resource_id=character.id,
                title=character.name,
                subtitle=character.identity,
                summary=self._trim(summary, 180),
                evidence=evidence,
                tags=list(character.tags or [])[:6],
                metadata={"source": character.source or "manual"},
            )
            items.append(item.model_dump(exclude_none=True))
        return items

    def _build_locations(
        self,
        world_settings: Iterable[GlobalWorldSetting],
        chapter_title: Optional[str],
    ) -> List[dict]:
        items: List[dict] = []
        for setting in world_settings:
            key_locations = self._normalize_locations(setting.key_locations)
            for location in key_locations:
                evidence = self._make_evidence(location.get("evidence") or setting.description)
                items.append(
                    ResourcePlanItem(
                        resource_id=None,
                        title=location["name"],
                        subtitle=location.get("category") or setting.name,
                        summary=self._trim(location.get("description"), 160),
                        evidence=evidence,
                        metadata={"world_setting_id": setting.id, "chapter_hint": chapter_title},
                    ).model_dump(exclude_none=True)
                )
        return items[:8]

    def _build_props(self, artifacts: Iterable[GlobalArtifact], materials: Iterable[Material]) -> List[dict]:
        items: List[dict] = []
        for artifact in artifacts:
            summary = artifact.description or artifact.abilities
            items.append(
                ResourcePlanItem(
                    resource_id=artifact.id,
                    title=artifact.name,
                    subtitle=artifact.category,
                    summary=self._trim(summary, 140),
                    evidence=self._make_evidence(artifact.limitations or summary),
                    metadata={"type": "artifact"},
                ).model_dump(exclude_none=True)
            )
        for material in materials:
            if material.status != "published":
                continue
            summary = material.summary or material.content
            items.append(
                ResourcePlanItem(
                    resource_id=material.id,
                    title=material.title,
                    subtitle=material.subtitle,
                    summary=self._trim(summary, 140),
                    evidence=self._make_evidence(material.content),
                    metadata={"type": "material", "category_id": material.category_id},
                ).model_dump(exclude_none=True)
            )
        return items[:10]

    def _build_rules(self, world_settings: Iterable[GlobalWorldSetting], project: NovelProject) -> List[dict]:
        items: List[dict] = []
        for setting in world_settings:
            for idx, rule in enumerate(self._split_rules(setting.core_rules)):
                items.append(
                    ResourcePlanItem(
                        resource_id=setting.id,
                        title=f"{setting.name} · 規則 {idx + 1}",
                        subtitle="World Rule",
                        summary=self._trim(rule, 160),
                        evidence=self._make_evidence(rule),
                        metadata={"world_setting_id": setting.id},
                    ).model_dump(exclude_none=True)
                )
        if not items and project.blueprint and isinstance(project.blueprint.world_setting, dict):
            summary = project.blueprint.world_setting.get("summary")
            items.append(
                ResourcePlanItem(
                    resource_id=None,
                    title="世界觀概述",
                    subtitle=project.title,
                    summary=self._trim(summary, 160),
                    evidence=self._make_evidence(summary),
                    metadata={"source": "blueprint"},
                ).model_dump(exclude_none=True)
            )
        return items[:8]

    def _build_quotes(
        self,
        project: NovelProject,
        payload: ResourcePlanGenerateRequest,
        materials: Iterable[Material],
    ) -> List[dict]:
        items: List[dict] = []
        if payload.outline_hint:
            items.append(
                ResourcePlanItem(
                    resource_id=None,
                    title=payload.chapter_title or "章節指示",
                    subtitle="Outline Hint",
                    summary=self._trim(payload.outline_hint, 200),
                    evidence=self._make_evidence(payload.outline_hint, max_words=18),
                    metadata={"type": "outline_hint"},
                ).model_dump(exclude_none=True)
            )
        if project.blueprint and project.blueprint.one_sentence_summary:
            items.append(
                ResourcePlanItem(
                    resource_id=None,
                    title="作品一句話摘要",
                    subtitle="Blueprint",
                    summary=self._trim(project.blueprint.one_sentence_summary, 160),
                    evidence=self._make_evidence(project.blueprint.one_sentence_summary, max_words=16),
                    metadata={"type": "blueprint"},
                ).model_dump(exclude_none=True)
            )
        for material in materials:
            if not material.content:
                continue
            items.append(
                ResourcePlanItem(
                    resource_id=material.id,
                    title=material.title,
                    subtitle="素材引用",
                    summary=self._trim(material.content, 200),
                    evidence=self._make_evidence(material.summary or material.content, max_words=20),
                    metadata={"type": "material_quote", "category_id": material.category_id},
                ).model_dump(exclude_none=True)
            )
        return items[:10]

    def _build_resource_request(
        self,
        project: NovelProject,
        payload: ResourcePlanGenerateRequest,
        missing_categories: Sequence[str],
    ) -> str:
        lines = [
            "# Resource Request",
            f"- Project: {project.title}",
            f"- Chapter: {payload.chapter_title or payload.chapter_number or payload.chapter_id or '-'}",
            "",
            "## Missing Buckets",
        ]
        for category in missing_categories:
            lines.append(f"- [ ] 補齊 `{category}` 的素材（角色卡/場景描述/規則說明）")
        if payload.outline_hint:
            lines.extend(["", "## Outline Hint", payload.outline_hint])
        return "\n".join(lines)

    def _serialize_plan(self, plan) -> ResourcePlanRead:
        evidence = plan.evidence_json or {}
        sections = {
            "cast": plan.cast_json or [],
            "locations": plan.locations_json or [],
            "props": plan.props_json or [],
            "rules": plan.rules_json or [],
            "quotes": plan.quotes_json or [],
        }
        toon_packet = self._render_toon(sections)
        token_stats = self._estimate_token_stats(sections, toon_packet)
        return ResourcePlanRead(
            id=plan.id,
            project_id=plan.project_id,
            chapter_id=plan.chapter_id,
            source=plan.source,
            cast=[ResourcePlanItem(**item) for item in sections["cast"]],
            locations=[ResourcePlanItem(**item) for item in sections["locations"]],
            props=[ResourcePlanItem(**item) for item in sections["props"]],
            rules=[ResourcePlanItem(**item) for item in sections["rules"]],
            quotes=[ResourcePlanItem(**item) for item in sections["quotes"]],
            missing_categories=evidence.get("missing_categories", []),
            resource_request=evidence.get("resource_request"),
            notes=plan.notes,
            toon_packet=toon_packet or None,
            token_stats=token_stats,
            created_at=plan.created_at,
            updated_at=plan.updated_at,
        )

    @staticmethod
    def _trim(text: Optional[str], limit: int) -> Optional[str]:
        if not text:
            return None
        stripped = text.strip()
        if len(stripped) <= limit:
            return stripped
        return f"{stripped[:limit].rstrip()}..."

    @staticmethod
    def _make_evidence(text: Optional[str], max_words: int = 24) -> Optional[str]:
        if not text:
            return None
        words = text.strip().split()
        if len(words) <= max_words:
            return " ".join(words)
        return " ".join(words[:max_words]) + "..."

    def _render_toon(self, sections: Dict[str, List[dict]]) -> str:
        lines: List[str] = []
        for section_key, items in sections.items():
            if not items:
                continue
            heading = section_key.replace("_", " ").title()
            lines.append(f"== {heading}")
            for item in items:
                title = item.get("title") or "未命名"
                lines.append(f"- {title}")
                subtitle = item.get("subtitle")
                if subtitle:
                    lines.append(f"  subtitle: {subtitle}")
                summary = item.get("summary")
                if summary:
                    lines.append(f"  summary: {summary}")
                evidence = item.get("evidence")
                if evidence:
                    lines.append(f"  evidence: {evidence}")
                tags = item.get("tags") or []
                if tags:
                    lines.append(f"  tags: {', '.join(tags[:5])}")
        return "\n".join(lines)

    def _estimate_token_stats(
        self,
        sections: Dict[str, List[dict]],
        toon_packet: str,
    ) -> Optional[ResourcePlanTokenStats]:
        if not sections:
            return None
        json_payload = json.dumps(sections, ensure_ascii=False, indent=2)
        json_chars = len(json_payload)
        toon_chars = len(toon_packet or "")
        if json_chars == 0:
            return ResourcePlanTokenStats(
                json_chars=0,
                toon_chars=toon_chars,
                delta_chars=-toon_chars,
                delta_percent=0.0,
            )
        delta = json_chars - toon_chars
        percent = round((delta / json_chars) * 100, 2)
        return ResourcePlanTokenStats(
            json_chars=json_chars,
            toon_chars=toon_chars,
            delta_chars=delta,
            delta_percent=percent,
        )

    async def _record_token_usage(
        self,
        project_id: str,
        chapter_id: Optional[int],
        plan: ResourcePlanRead,
        stage: str,
    ) -> None:
        if not settings.enable_token_meter:
            return
        stats = plan.token_stats
        if not stats:
            return
        metadata = {
            "stage": stage,
            "flow": "resource_plan",
            "total_tokens": 0,
            "cost": 0.0,
            "context_packet": {
                "format": "toon",
                "json_chars": stats.json_chars,
                "toon_chars": stats.toon_chars,
                "delta_chars": stats.delta_chars,
                "delta_percent": stats.delta_percent,
            },
        }
        try:
            await self.token_meter_service.record_usage(
                project_id=project_id,
                chapter_id=chapter_id,
                provider="system",
                model="resource-binder",
                prompt_tokens=0,
                completion_tokens=0,
                context_tokens=0,
                cost_override=0.0,
                metadata=metadata,
            )
        except HTTPException:
            return

    @staticmethod
    def _normalize_locations(raw) -> List[dict]:
        if not raw:
            return []
        locations: List[dict] = []
        iterable = raw.values() if isinstance(raw, dict) else raw
        if not isinstance(iterable, Iterable):
            return []
        for item in iterable:
            if isinstance(item, dict):
                name = item.get("name") or item.get("title")
                if name:
                    locations.append({"name": name, "description": item.get("description"), "category": item.get("category")})
            elif isinstance(item, str):
                locations.append({"name": item, "description": None})
        return locations

    @staticmethod
    def _split_rules(raw: Optional[str]) -> List[str]:
        if not raw:
            return []
        return [line.strip() for line in raw.splitlines() if line.strip()][:10]
