from typing import Optional, Dict

from sqlalchemy.ext.asyncio import AsyncSession

from ..models import LLMConfig
from ..repositories.llm_config_repository import LLMConfigRepository
from ..schemas.llm_config import LLMConfigCreate, LLMConfigRead

COUNCIL_SLOT_ALIASES = {
    "strategist": "strategist",
    "alpha": "strategist",
    "lead": "strategist",
    "prosecutor": "prosecutor",
    "beta": "prosecutor",
    "critic": "prosecutor",
    "commercial": "commercial",
    "gamma": "commercial",
    "advisor": "commercial",
}
COUNCIL_SLOT_FALLBACK_LABELS = {
    "strategist": "策士（OpenAI）",
    "prosecutor": "檢察官（Anthropic）",
    "commercial": "商業顧問（DeepSeek）",
}

FLOW_ALIAS_MAP: Dict[str, str] = {
    "concept": "concept",
    "inspiration": "concept",
    "seed": "concept",
    "blueprint": "blueprint",
    "outline": "outline",
    "writing": "writing",
    "writer": "writing",
    "evaluation": "evaluation",
    "review": "evaluation",
    "extraction": "extraction",
    "summary": "extraction",
    "inspiration_engine": "inspiration",
    "assistant": "assistant",
    "chat_assistant": "assistant",
    "council": "council",
    "model_council": "council",
}
FLOW_ORDER = [
    "concept",
    "blueprint",
    "outline",
    "writing",
    "evaluation",
    "extraction",
    "inspiration",
    "assistant",
    "council",
]


class LLMConfigService:
    """用户自定义 LLM 配置服务。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = LLMConfigRepository(session)

    async def upsert_config(self, user_id: int, payload: LLMConfigCreate) -> LLMConfigRead:
        instance = await self.repo.get_by_user(user_id)
        data = payload.model_dump(exclude_unset=True)
        if "llm_provider_url" in data and data["llm_provider_url"] is not None:
            # HttpUrl 类型在 sqlite 中无法直接写入，需要提前转为字符串
            data["llm_provider_url"] = str(data["llm_provider_url"])
        if "embedding_base_url" in data and data["embedding_base_url"] is not None:
            data["embedding_base_url"] = str(data["embedding_base_url"])
        if "rerank_model" in data and data["rerank_model"] is not None:
            data["rerank_model"] = str(data["rerank_model"])

        provider = data.get("embedding_provider")
        if provider == "system":
            data["embedding_provider"] = None
            data["embedding_base_url"] = None
            data["embedding_api_key"] = None
            data["embedding_model"] = None
        elif provider:
            data["embedding_provider"] = provider.lower()

        rerank_provider = data.get("rerank_provider")
        if rerank_provider == "system":
            data["rerank_provider"] = None
            data["rerank_model"] = None
        elif rerank_provider:
            data["rerank_provider"] = rerank_provider.lower()

        council_config = data.get("council_config")
        if "council_config" in data:
            data["council_config"] = self._normalize_council_config(council_config)

        if "flow_overrides" in data:
            data["flow_overrides"] = self._normalize_flow_overrides(data.get("flow_overrides"))

        if instance:
            await self.repo.update_fields(instance, **data)
        else:
            instance = LLMConfig(user_id=user_id, **data)
            await self.repo.add(instance)
        await self.session.commit()
        return LLMConfigRead.model_validate(instance)

    async def get_config(self, user_id: int) -> Optional[LLMConfigRead]:
        instance = await self.repo.get_by_user(user_id)
        return LLMConfigRead.model_validate(instance) if instance else None

    async def delete_config(self, user_id: int) -> bool:
        instance = await self.repo.get_by_user(user_id)
        if not instance:
            return False
        await self.repo.delete(instance)
        await self.session.commit()
        return True

    def _normalize_council_config(self, council_config: Optional[dict]) -> Optional[dict]:
        if not council_config:
            return None
        enabled = bool(council_config.get("enabled", False))
        vote_strategy = council_config.get("vote_strategy") or "two_thirds"
        models = council_config.get("models") or []
        normalized_models: list[dict] = []
        for model in models:
            slot = self._normalize_slot(model.get("slot"))
            if not slot:
                continue
            temperature = model.get("temperature")
            if temperature is not None:
                try:
                    temperature = float(temperature)
                except (TypeError, ValueError):
                    temperature = None
            weight = model.get("weight")
            if weight is not None:
                try:
                    weight = float(weight)
                except (TypeError, ValueError):
                    weight = None
            entry = {
                "slot": slot,
                "label": model.get("label") or COUNCIL_SLOT_FALLBACK_LABELS.get(slot),
                "provider": (model.get("provider") or "").strip().lower() or None,
                "base_url": str(model.get("base_url")).strip() if model.get("base_url") else None,
                "model": (model.get("model") or "").strip() or None,
                "temperature": temperature,
                "weight": weight,
            }
            normalized_models.append(entry)
        if not enabled and not normalized_models:
            return None
        return {
            "enabled": enabled,
            "vote_strategy": vote_strategy,
            "models": normalized_models,
        }

    def _normalize_slot(self, slot: Optional[str]) -> Optional[str]:
        if not slot:
            return None
        key = slot.strip().lower()
        canonical = COUNCIL_SLOT_ALIASES.get(key)
        return canonical

    def _normalize_flow_overrides(self, overrides: Optional[list]) -> Optional[list]:
        if not overrides:
            return None
        normalized: list[dict] = []
        latest_map: Dict[str, dict] = {}
        for entry in overrides:
            if not entry:
                continue
            raw_flow = entry.get("flow")
            flow = self._canonical_flow(raw_flow)
            if not flow:
                continue
            provider = (entry.get("provider") or "").strip() or None
            base_url_value = entry.get("base_url")
            base_url = str(base_url_value).strip() if base_url_value else None
            model = (entry.get("model") or "").strip() or None
            api_key = (entry.get("api_key") or "").strip() or None
            if not any([provider, base_url, model, api_key]):
                latest_map.pop(flow, None)
                continue
            latest_map[flow] = {
                "flow": flow,
                "provider": provider,
                "base_url": base_url,
                "model": model,
                "api_key": api_key,
            }
        normalized.extend(latest_map[flow] for flow in FLOW_ORDER if flow in latest_map)
        return normalized or None

    def _canonical_flow(self, raw_flow: Optional[str]) -> Optional[str]:
        if not raw_flow:
            return None
        key = raw_flow.strip().lower()
        return FLOW_ALIAS_MAP.get(key)
