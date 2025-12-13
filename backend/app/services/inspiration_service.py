from __future__ import annotations

import hashlib
import json
import random
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import HTTPException

from ..core.config import settings
from ..repositories.creative_repository import CreativeRepository
from ..repositories.material_repository import MaterialRepository
from ..repositories.resource_library_repository import ResourceLibraryRepository
from ..services.novel_service import NovelService
from ..services.token_meter_service import TokenMeterService
from ..utils.context_packet import compute_token_savings, render_toon_packet
from ..schemas.inspiration import (
    Archetype,
    Artifact,
    Faction,
    GeoAsset,
    IdeaEvaluation,
    InspirationAdoptRequest,
    InspirationDraft,
    InspirationEvaluateRequest,
    InspirationGenerateRequest,
    CreativeNodeRead,
    SkillBranch,
    SkillTree,
    WorldSeed,
)


class InspirationService:
    """提供 v1.3 Inspiration Hub 所需的草案/評估結果。"""

    def __init__(self, session):
        self.session = session
        self.novel_service = NovelService(session)
        self.creative_repo = CreativeRepository(session)
        self.resource_repo = ResourceLibraryRepository(session)
        self.material_repo = MaterialRepository(session)
        self.token_meter_service = TokenMeterService(session)

    async def generate_draft(
        self,
        user_id: int,
        payload: InspirationGenerateRequest,
    ) -> InspirationDraft:
        rng = self._rng_from_seed(payload.seed_text, payload.scope)
        resource_context: list[dict] | None = None
        material_context: list[dict] | None = None
        if payload.project_id and (payload.include_resources or payload.include_materials):
            try:
                project = await self.novel_service.ensure_project_owner(payload.project_id, user_id)
            except Exception:
                project = None
            if project and payload.include_resources:
                links = await self.resource_repo.get_project_linked_resources(project_id=payload.project_id)
                resource_context = await self._collect_resource_summaries(links)
            if payload.include_materials:
                material_context = await self._collect_material_summaries(user_id=user_id)

        world_seed = WorldSeed(
            energy=self._pick(
                rng,
                [
                    "以夢為貨幣的量子熔爐",
                    "山海經獸骨轉化的靈素",
                    "重力債券驅動的浮空城",
                    "星界潮汐帶來的情緒能量",
                ],
            ),
            religion=self._pick(
                rng,
                [
                    "崇拜失落音階的共鳴教團",
                    "以記憶雕刻命運的祭師系統",
                    "三位一體的 AI 祖靈",
                    "每七日輪替的造物議庭",
                ],
            ),
            politics=self._pick(
                rng,
                [
                    "行會聯邦與機巧王朝暗戰",
                    "由小說家議會票選現實走向",
                    "跨維度殖民公司 vs. 在地反抗軍",
                    "封印於時間稜鏡內的攝政者",
                ],
            ),
            climate=self._pick(
                rng,
                [
                    "晝夜以情緒轉速為界",
                    "雨水落地後變為光螢",
                    "季節由遺忘度觸發",
                    "每逢潮汐會複製一座城市",
                ],
            ),
            technology=self._pick(
                rng,
                [
                    "以敘事語法編寫的模塊鍊",
                    "半有機半神經的魔導硬件",
                    "透過口述合約驅動的算力市場",
                    "用夢境壓縮訊號傳輸的網路",
                ],
            ),
            time_rules=self._pick(
                rng,
                [
                    "記憶越鮮明時間越慢",
                    "法令級別事件可回溯一次",
                    "城市以章節為單位重啟",
                    "三次許願後世界倒序",
                ],
            ),
        )

        archetypes = [
            Archetype(
                name=self._pick(rng, ["幻夢稅務官", "迷霧走私者", "遺詞編輯師", "流浪占星獸"]),
                motivation=self._pick(
                    rng,
                    [
                        "想證明人類仍能掌控故事",
                        "為家族贖回被抵押的時間",
                        "追捕自我分裂出去的影子",
                        "尋找能喚醒文明的核心旋律",
                    ],
                ),
                flaw=self._pick(
                    rng,
                    [
                        "會在壓力下自動啟動預言語",
                        "只信任數據導致人際破裂",
                        "因失眠而與幻影對話",
                        "懼怕被再次寫入別人故事",
                    ],
                ),
                trauma=self._pick(
                    rng,
                    [
                        "曾被迫作為 AI 的語料庫",
                        "失去聲音整整七年",
                        "親眼看見城市被輪迴擦除",
                        "遭到委員會影子測試拋棄",
                    ],
                ),
                arc_start=self._pick(
                    rng,
                    [
                        "被調派到靈感黑市當臥底",
                        "收到一封未來寄出的辭職信",
                        "在夢境法庭上為敵人辯護",
                        "接管失控的創作引擎",
                    ],
                ),
            )
            for _ in range(3)
        ]

        skill_tree = SkillTree(
            core_system=self._pick(
                rng,
                [
                    "失真敘事系統：透過改寫現實文法施展能力",
                    "因果利息系統：預支情節後須償還代價",
                    "靈感冶煉系統：把記憶鍊成可攜式法則",
                ],
            ),
            branches=[
                SkillBranch(
                    name=self._pick(
                        rng,
                        ["共鳴編輯", "時間織匠", "夢境稅務", "修辭兵裝"],
                    ),
                    cost=self._pick(
                        rng,
                        [
                            "消耗與夥伴的關係值",
                            "永久失去一段童年記憶",
                            "需支付額外 Token 預算",
                        ],
                    ),
                    unlock=self._pick(
                        rng,
                        [
                            "完成三次影子測試",
                            "在 Council 中獲 2/3 票數",
                            "使用 ResourceBinder 串接完整世界規則",
                        ],
                    ),
                    counter=self._pick(
                        rng,
                        [
                            "被小說審計局抽查將重置",
                            "遭遇失語咒時無效",
                            "每使用一次，就會暴露行蹤",
                        ],
                    ),
                )
                for _ in range(3)
            ],
        )

        geo_assets = [
            GeoAsset(
                name=self._pick(
                    rng,
                    ["倒懸港都", "碎句沙漠", "永夜圖書塔", "裂痕之城"],
                ),
                description=self._pick(
                    rng,
                    [
                        "城市依據讀者情緒浮沉",
                        "大地覆滿未完成的句子",
                        "被禁書籍在夜間復甦",
                        "時間裂縫讓過去街區重疊",
                    ],
                ),
                symbolism=self._pick(
                    rng,
                    [
                        "象徵被遺忘的篇章",
                        "代表創作與商業的拉鋸",
                        "提醒創作者不能被 AI 支配",
                    ],
                ),
                hazards=self._pick(
                    rng,
                    [
                        "步入錯誤語法會被系統封存",
                        "潮汐會複製人格",
                        "過量靈感會引發失控",
                    ],
                ),
            )
            for _ in range(2)
        ]

        artifacts = [
            Artifact(
                name=self._pick(
                    rng,
                    ["稜鏡草稿鎖", "委員會權杖", "逆敘筆記本", "永燃 Token 燈"],
                ),
                origin=self._pick(
                    rng,
                    [
                        "由三模型委員會試運行產生",
                        "在批次任務意外中覺醒",
                        "由 Inspiration Engine 失控衍生",
                    ],
                ),
                ability=self._pick(
                    rng,
                    [
                        "可暫時凍結故事分支",
                        "允許使用者審計任何 prompt",
                        "能聽見角色未說出的秘密",
                    ],
                ),
                limitation=self._pick(
                    rng,
                    [
                        "每使用一次需要犧牲 1 小時現實記憶",
                        "若被模型拒絕，將永遠失效",
                        "需經 Council 批准方可啟動",
                    ],
                ),
            )
            for _ in range(2)
        ]

        factions = [
            Faction(
                name=self._pick(rng, ["靈感貨幣委員會", "書寫無政府聯盟", "情節租賃公司"]),
                doctrine=self._pick(
                    rng,
                    [
                        "主張每個靈感必須註冊並課稅",
                        "相信故事應由群體即時共創",
                        "以演算法衡量所有創作的商業價值",
                    ],
                ),
                goal=self._pick(
                    rng,
                    [
                        "控制 Inspiration Engine 的輸入管線",
                        "打開小說家的感官限制",
                        "讓 Model Council 永久休會",
                    ],
                ),
                weakness=self._pick(
                    rng,
                    [
                        "過度依賴 Token 預算",
                        "領袖被困在影子測試中",
                        "需要定期吞噬記憶維持存在",
                    ],
                ),
            )
            for _ in range(2)
        ]

        draft = InspirationDraft(
            seed_text=payload.seed_text,
            scope=payload.scope,
            strictness=payload.strictness,
            world_seed=world_seed,
            archetypes=archetypes,
            skill_tree=skill_tree,
            geo_assets=geo_assets,
            artifacts=artifacts,
            factions=factions,
            generated_at=datetime.now(timezone.utc),
            persona=payload.persona,
            resource_context=resource_context,
            material_context=material_context,
        )
        await self._record_generation_stats(payload.project_id, draft)
        return draft

    async def evaluate_idea(
        self,
        user_id: int,
        payload: InspirationEvaluateRequest,
    ) -> IdeaEvaluation:
        rng = self._rng_from_seed(payload.seed_text, payload.scope or "world")
        novelty = round(rng.uniform(0.6, 0.95), 2)
        consistency = round(rng.uniform(0.55, 0.9), 2)
        coherence = round(rng.uniform(0.5, 0.9), 2)
        usability = round(rng.uniform(0.5, 0.95), 2)
        comments = [
            "延伸 ResourceBinder 可直接引用的世界規則。",
            "建議把主角缺陷與世界稅制掛勾，方便委員會審查。",
            "可在 Token Dashboard 設提醒，避免靈感配額爆表。",
        ]
        rng.shuffle(comments)
        evaluation = IdeaEvaluation(
            novelty=novelty,
            consistency=consistency,
            coherence=coherence,
            usability=usability,
            comments=comments[:2],
            decided_by_council=bool(rng.getrandbits(1)),
            suggested_action="建議送交 Model Council 進行一次影子測試" if usability > 0.75 else "可先進入 Inspiration Hub 迭代",
        )
        if payload.project_id:
            await self.novel_service.ensure_project_owner(payload.project_id, user_id)
            await self.creative_repo.create_evaluation(
                project_id=payload.project_id,
                node_id=None,
                novelty=evaluation.novelty,
                consistency=evaluation.consistency,
                coherence=evaluation.coherence,
                usability=evaluation.usability,
                comments=evaluation.comments,
                decided_by_council=evaluation.decided_by_council,
            )
            await self.session.commit()
            await self._record_meter_usage(
                project_id=payload.project_id,
                stage="inspiration.evaluate",
                metadata={
                    "novelty": evaluation.novelty,
                    "consistency": evaluation.consistency,
                    "coherence": evaluation.coherence,
                    "usability": evaluation.usability,
                    "decided_by_council": evaluation.decided_by_council,
                },
            )
        return evaluation

    async def adopt_draft(
        self,
        user_id: int,
        payload: InspirationAdoptRequest,
    ) -> list[CreativeNodeRead]:
        await self.novel_service.ensure_project_owner(payload.project_id, user_id)
        created_nodes = []

        async def add_node(name: str, node_type: str, summary: Optional[str], payload_json: Optional[dict], parent_id: Optional[int] = None):
            node = await self.creative_repo.create_node(
                project_id=payload.project_id,
                name=name,
                type=node_type,
                summary=summary,
                payload_json=payload_json,
                parent_id=parent_id,
            )
            created_nodes.append(node)
            return node

        world_seed_node = await add_node(
            name=f"{payload.draft.seed_text} · World Seed",
            node_type="world",
            summary=f"{payload.draft.world_seed.energy} / {payload.draft.world_seed.politics}",
            payload_json=payload.draft.world_seed.model_dump(),
        )

        for archetype in payload.draft.archetypes:
            await add_node(
                name=archetype.name,
                node_type="archetype",
                summary=archetype.motivation,
                payload_json=archetype.model_dump(),
                parent_id=world_seed_node.id,
            )

        skill_node = await add_node(
            name=payload.draft.skill_tree.core_system,
            node_type="skill_tree",
            summary=" | ".join(branch.name for branch in payload.draft.skill_tree.branches[:3]),
            payload_json=payload.draft.skill_tree.model_dump(),
            parent_id=world_seed_node.id,
        )

        for geo in payload.draft.geo_assets:
            await add_node(
                name=geo.name,
                node_type="geo",
                summary=geo.description,
                payload_json=geo.model_dump(),
                parent_id=world_seed_node.id,
            )

        for artifact in payload.draft.artifacts:
            await add_node(
                name=artifact.name,
                node_type="artifact",
                summary=artifact.ability,
                payload_json=artifact.model_dump(),
                parent_id=skill_node.id,
            )

        for faction in payload.draft.factions:
            await add_node(
                name=faction.name,
                node_type="faction",
                summary=faction.goal,
                payload_json=faction.model_dump(),
                parent_id=world_seed_node.id,
            )

        await self.session.commit()
        node_reads = [CreativeNodeRead.model_validate(node) for node in created_nodes]
        await self._record_adopt_stats(payload.project_id, payload.draft, len(node_reads))
        return node_reads

    def _rng_from_seed(self, seed_text: str, scope: str) -> random.Random:
        digest = hashlib.sha256(f"{seed_text}:{scope}".encode("utf-8")).hexdigest()
        return random.Random(int(digest, 16))

    def _pick(self, rng: random.Random, options: List[str]) -> str:
        return rng.choice(options)

    async def _collect_resource_summaries(self, links) -> list[dict]:
        grouped = {
            "character": [],
            "world_setting": [],
            "organization": [],
            "artifact": [],
            "event": [],
        }
        loaders = {
            "character": self.resource_repo.get_global_character,
            "world_setting": self.resource_repo.get_global_world_setting,
            "organization": self.resource_repo.get_global_organization,
            "artifact": self.resource_repo.get_global_artifact,
            "event": self.resource_repo.get_global_event,
        }
        for link in links[:20]:
            loader = loaders.get(link.resource_type)
            if not loader:
                continue
            record = await loader(link.resource_id)
            if record:
                grouped[link.resource_type].append(record)

        summaries: list[dict] = []
        for key, records in grouped.items():
            for record in records[:5]:
                summaries.append(
                    {
                        "type": key,
                        "name": getattr(record, "name", None) or getattr(record, "title", None) or f"{key}#{record.id}",
                        "summary": getattr(record, "summary", None) or getattr(record, "description", None),
                        "tags": getattr(record, "tags", None),
                    }
                )
        return summaries

    async def _collect_material_summaries(self, user_id: int) -> list[dict]:
        materials = await self.material_repo.list_materials(limit=8, status="published")
        if not materials:
            materials = await self.material_repo.list_materials(limit=5, status=None)
        summaries: list[dict] = []
        for material in materials:
            summaries.append(
                {
                    "title": material.title,
                    "category_id": material.category_id,
                    "summary": material.summary or (material.content[:120] if material.content else None),
                    "tags": material.tags,
                    "status": material.status,
                }
            )
        return summaries

    async def _record_generation_stats(self, project_id: Optional[str], draft: InspirationDraft) -> None:
        if not project_id:
            return
        stats = self._compute_packet_stats(draft.model_dump(mode="json"))
        await self._record_meter_usage(
            project_id=project_id,
            stage="inspiration.generate",
            context_stats=stats,
        )

    async def _record_adopt_stats(self, project_id: str, draft: InspirationDraft, nodes_count: int) -> None:
        stats = self._compute_packet_stats(draft.model_dump(mode="json"))
        await self._record_meter_usage(
            project_id=project_id,
            stage="inspiration.adopt",
            context_stats=stats,
            metadata={"nodes": nodes_count},
        )

    def _compute_packet_stats(self, payload: dict) -> Optional[dict]:
        try:
            json_payload = json.dumps(payload, ensure_ascii=False, indent=2)
            toon_packet = render_toon_packet(payload)
            return compute_token_savings(json_payload, toon_packet)
        except Exception:
            return None

    async def _record_meter_usage(
        self,
        *,
        project_id: Optional[str],
        stage: str,
        context_stats: Optional[dict] = None,
        metadata: Optional[dict] = None,
    ) -> None:
        if not project_id or not settings.enable_token_meter:
            return
        payload_meta = {"stage": stage, "flow": "inspiration", "total_tokens": 0, "cost": 0.0}
        if metadata:
            payload_meta.update(metadata)
        if context_stats:
            payload_meta["context_packet"] = {"format": "toon", **context_stats}
        try:
            await self.token_meter_service.record_usage(
                project_id=project_id,
                chapter_id=None,
                provider="system",
                model="inspiration-engine",
                prompt_tokens=0,
                completion_tokens=0,
                context_tokens=0,
                cost_override=0.0,
                metadata=payload_meta,
            )
        except HTTPException:
            return
