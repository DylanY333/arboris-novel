from __future__ import annotations

import re
from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from ..models import PlotEdge, PlotNode, StorylineMap
from ..schemas.dramatic import PlotEdgeCreate, PlotEdgeRead, PlotNodeCreate, PlotNodeRead, StorylineMapCreate, StorylineMapRead
from .llm_service import LLMService


class PlotStructureService:
    """占位：章節文本 → 深層劇情節點/邊/故事線，後續接 LLM 或規則。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.llm_service = LLMService(session)

    async def extract_structure(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        chapter_text: str,
        hints: Optional[dict] = None,
    ) -> tuple[List[PlotNodeCreate], List[PlotEdgeCreate], List[StorylineMapCreate]]:
        """
        優先使用 LLM 抽取 Deep Plot；失敗則退回規則：
        - LLM JSON 期望格式：{"nodes":[{title,summary,node_type,sequence_label,storyline,time_marker}], "edges":[{src_index,dst_index,rel,weight,note}]}
        - 規則：切句產生事件節點，依順序建立因果邊，並標示單一路線。
        """
        llm_nodes, llm_edges, llm_storylines = await self._try_llm_extract(
            project_id=project_id, chapter_id=chapter_id, chapter_text=chapter_text, hints=hints
        )
        if llm_nodes or llm_edges or llm_storylines:
            return llm_nodes, llm_edges, llm_storylines
        return self._rule_based_extract(project_id, chapter_id, chapter_text, hints)

    async def save_nodes_edges(
        self,
        nodes: List[PlotNodeCreate],
        edges: List[PlotEdgeCreate],
        storylines: List[StorylineMapCreate],
    ) -> tuple[List[PlotNodeRead], List[PlotEdgeRead], List[StorylineMapRead]]:
        node_records: list[PlotNode] = []
        edge_records: list[PlotEdge] = []
        story_records: list[StorylineMap] = []

        for item in nodes:
            record = PlotNode(
                project_id=item.project_id,
                chapter_id=item.chapter_id,
                title=item.title,
                summary=item.summary,
                node_type=item.node_type,
                sequence_label=item.sequence_label,
                storyline=item.storyline,
                time_marker=item.time_marker,
                metadata_json=item.metadata,
            )
            self.session.add(record)
            node_records.append(record)

        await self.session.flush()
        id_map = {idx + 1: record.id for idx, record in enumerate(node_records)}

        for item in edges:
            record = PlotEdge(
                project_id=item.project_id,
                src_id=id_map.get(item.src_id, item.src_id),
                dst_id=id_map.get(item.dst_id, item.dst_id),
                rel=item.rel,
                weight=item.weight,
                note=item.note,
                metadata_json=item.metadata,
            )
            self.session.add(record)
            edge_records.append(record)

        for item in storylines:
            record = StorylineMap(
                project_id=item.project_id,
                chapter_id=item.chapter_id,
                storyline=item.storyline,
                summary=item.summary,
                metadata_json=item.metadata,
            )
            self.session.add(record)
            story_records.append(record)

        await self.session.commit()
        for record in node_records + edge_records + story_records:
            await self.session.refresh(record)

        return (
            [PlotNodeRead.model_validate(r) for r in node_records],
            [PlotEdgeRead.model_validate(r) for r in edge_records],
            [StorylineMapRead.model_validate(r) for r in story_records],
        )

    async def _try_llm_extract(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        chapter_text: str,
        hints: Optional[dict],
    ) -> tuple[List[PlotNodeCreate], List[PlotEdgeCreate], List[StorylineMapCreate]]:
        prompt = (
            "你是劇情結構分析師，請輸出 JSON："
            '{"nodes":[{"title":"","summary":"","node_type":"event|motive|rule|theme","sequence_label":"S1~S8","storyline":"A|B|C|Shadow","time_marker":""}],'
            '"edges":[{"src_index":1,"dst_index":2,"rel":"causes|conflicts|follows","weight":1.0,"note":""}],'
            '"storylines":[{"storyline":"A","summary":"..."}]}'
        )
        try:
            response = await self.llm_service.get_llm_response(
                system_prompt=prompt,
                conversation_history=[{"role": "user", "content": chapter_text[:8000]}],
                temperature=0.25,
                user_id=None,
                timeout=180.0,
                project_id=project_id,
                chapter_id=chapter_id,
                meter_metadata={"stage": "dramatic.plot_extract", "flow": "plot_extract"},
                flow="plot_extract",
                response_format="json_object",
            )
            if isinstance(response, str):
                import json as _json

                data = _json.loads(response)
            else:
                data = response
            nodes_payload = data.get("nodes") or []
            edges_payload = data.get("edges") or []
            stories_payload = data.get("storylines") or []

            nodes: list[PlotNodeCreate] = []
            for item in nodes_payload:
                try:
                    nodes.append(
                        PlotNodeCreate(
                            project_id=project_id,
                            chapter_id=chapter_id,
                            title=item.get("title") or "事件",
                            summary=item.get("summary"),
                            node_type=item.get("node_type") or "event",
                            sequence_label=item.get("sequence_label") or self._sequence_label(len(nodes) + 1),
                            storyline=item.get("storyline") or (hints or {}).get("storyline") or "A",
                            time_marker=item.get("time_marker"),
                            metadata={"auto": False, "llm": True},
                        )
                    )
                except Exception:
                    continue

            edges: list[PlotEdgeCreate] = []
            for item in edges_payload:
                try:
                    edges.append(
                        PlotEdgeCreate(
                            project_id=project_id,
                            src_id=int(item.get("src_index") or 1),
                            dst_id=int(item.get("dst_index") or 2),
                            rel=item.get("rel") or "causes",
                            weight=float(item.get("weight") or 1.0),
                            note=item.get("note"),
                            metadata={"auto": False, "llm": True},
                        )
                    )
                except Exception:
                    continue

            storylines: list[StorylineMapCreate] = []
            for item in stories_payload:
                try:
                    storylines.append(
                        StorylineMapCreate(
                            project_id=project_id,
                            chapter_id=chapter_id,
                            storyline=item.get("storyline") or "A",
                            summary=item.get("summary"),
                            metadata={"auto": False, "llm": True},
                        )
                    )
                except Exception:
                    continue

            return nodes, edges, storylines
        except Exception:  # pragma: no cover - LLM 失敗回退規則
            return [], [], []

    def _rule_based_extract(
        self,
        project_id: str,
        chapter_id: Optional[int],
        chapter_text: str,
        hints: Optional[dict],
    ) -> tuple[List[PlotNodeCreate], List[PlotEdgeCreate], List[StorylineMapCreate]]:
        sentences = self._split_sentences(chapter_text)[:5]
        nodes: list[PlotNodeCreate] = []
        edges: list[PlotEdgeCreate] = []
        storyline = (hints or {}).get("storyline") or "A"

        for idx, sentence in enumerate(sentences, start=1):
            nodes.append(
                PlotNodeCreate(
                    project_id=project_id,
                    chapter_id=chapter_id,
                    title=f"事件 {idx}",
                    summary=sentence[:180],
                    node_type="event",
                    sequence_label=self._sequence_label(idx),
                    storyline=storyline,
                    time_marker=f"T{idx}",
                    metadata={"auto": True},
                )
            )
            if idx > 1:
                edges.append(
                    PlotEdgeCreate(
                        project_id=project_id,
                        src_id=idx - 1,  # 暫以位置作為序號，寫入前會替換為實際 id
                        dst_id=idx,
                        rel="causes",
                        weight=1.0,
                        note="順序推導",
                        metadata={"auto": True},
                    )
                )
        storyline_records = [
            StorylineMapCreate(
                project_id=project_id,
                chapter_id=chapter_id,
                storyline=storyline,
                summary=f"章節 {chapter_id or ''} - {storyline}",
                metadata={"auto": True},
            )
        ]
        return nodes, edges, storyline_records
    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        parts = re.split(r"[。！？!?；;]\s*", text)
        return [p.strip() for p in parts if p and p.strip()]

    @staticmethod
    def _sequence_label(idx: int) -> str:
        labels = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]
        return labels[(idx - 1) % len(labels)]
