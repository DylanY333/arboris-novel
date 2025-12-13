from __future__ import annotations

import re
from typing import Iterable, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from ..models import RelationEdge
from ..schemas.dramatic import RelationEdgeCreate, RelationEdgeRead
from .llm_service import LLMService


class RelationshipExtractionService:
    """占位：章節文本 → 角色關係邊，後續可接 LLM/規則。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.llm_service = LLMService(session)

    async def extract_from_chapter(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        chapter_text: str,
        hints: Optional[dict] = None,
    ) -> List[RelationEdgeCreate]:
        """
        優先使用 LLM 抽取；如未配置或失敗，退回簡易規則：
        - LLM 輸出需為 JSON：[{source_name, target_name, relation_type, intensity, summary, sentiment}]
        - 規則：掃描句子，找出中文姓名樣式（2~4 字）作為角色，成對產生關係。
        """
        llm_relations = await self._try_llm_extract(project_id, chapter_id, chapter_text, hints=hints)
        if llm_relations:
            return llm_relations
        return self._rule_based_extract(project_id, chapter_id, chapter_text, hints=hints)

    async def save_relations(self, payloads: Iterable[RelationEdgeCreate]) -> List[RelationEdgeRead]:
        records: list[RelationEdge] = []
        for item in payloads:
            record = RelationEdge(
                project_id=item.project_id,
                chapter_id=item.chapter_id,
                source_name=item.source_name,
                target_name=item.target_name,
                relation_type=item.relation_type,
                intensity=item.intensity,
                sentiment=item.sentiment,
                summary=item.summary,
                metadata_json=item.metadata,
            )
            self.session.add(record)
            records.append(record)
        await self.session.commit()
        for record in records:
            await self.session.refresh(record)
        return [RelationEdgeRead.model_validate(r) for r in records]

    async def _try_llm_extract(
        self,
        project_id: str,
        chapter_id: Optional[int],
        chapter_text: str,
        hints: Optional[dict],
    ) -> List[RelationEdgeCreate]:
        prompt = (
            "你是關係抽取助手，請從章節中提取角色關係，輸出 JSON 陣列，格式："
            '[{"source_name": "A", "target_name": "B", "relation_type": "emotion|conflict|duty|power|secret|survival", "intensity": 0, "sentiment": "pos|neg|neu", "summary": "一句話描述"}]'
        )
        try:
            response = await self.llm_service.get_llm_response(
                system_prompt=prompt,
                conversation_history=[{"role": "user", "content": chapter_text[:6000]}],
                temperature=0.2,
                user_id=None,
                timeout=120.0,
                project_id=project_id,
                chapter_id=chapter_id,
                meter_metadata={"stage": "dramatic.relation_extract", "flow": "relation_extract"},
                flow="relation_extract",
                response_format="json_object",
            )
            data = response
            if isinstance(response, str):
                import json as _json

                data = _json.loads(response)
            items = data if isinstance(data, list) else data.get("relations") or []
            results: list[RelationEdgeCreate] = []
            for item in items:
                try:
                    results.append(
                        RelationEdgeCreate(
                            project_id=project_id,
                            chapter_id=chapter_id,
                            source_name=item.get("source_name"),
                            target_name=item.get("target_name"),
                            relation_type=item.get("relation_type") or "emotion",
                            intensity=max(-10, min(10, int(item.get("intensity", 0)))),
                            sentiment=item.get("sentiment"),
                            summary=item.get("summary"),
                            metadata={"auto": False, "llm": True},
                        )
                    )
                except Exception:
                    continue
            return results
        except Exception:  # pragma: no cover - LLM 失敗回退規則
            return []

    def _rule_based_extract(
        self,
        project_id: str,
        chapter_id: Optional[int],
        chapter_text: str,
        hints: Optional[dict],
    ) -> List[RelationEdgeCreate]:
        sentences = self._split_sentences(chapter_text)
        results: list[RelationEdgeCreate] = []
        relation_type = (hints or {}).get("default_relation") or "emotion"
        intensity = int((hints or {}).get("default_intensity") or 1)
        for sentence in sentences:
            names = self._extract_names(sentence)
            if len(names) < 2:
                continue
            src, dst = names[0], names[1]
            results.append(
                RelationEdgeCreate(
                    project_id=project_id,
                    chapter_id=chapter_id,
                    source_name=src,
                    target_name=dst,
                    relation_type=relation_type,
                    intensity=max(-10, min(10, intensity)),
                    sentiment=None,
                    summary=sentence[:140],
                    metadata={"auto": True, "rule": True},
                )
            )
        return results

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        parts = re.split(r"[。！？!?；;]\s*", text)
        return [p.strip() for p in parts if p and p.strip()]

    @staticmethod
    def _extract_names(text: str) -> List[str]:
        # 抓取 2~4 字中文名稱，保留出現順序且去重
        candidates = re.findall(r"[\u4e00-\u9fff]{2,4}", text)
        seen = set()
        ordered = []
        for name in candidates:
            if name in seen:
                continue
            seen.add(name)
            ordered.append(name)
            if len(ordered) >= 4:
                break
        return ordered
