from typing import Literal, Optional, List

from pydantic import BaseModel, AnyHttpUrl, Field


class CouncilModelConfig(BaseModel):
    slot: str = Field(description="模型槽位識別，例如 alpha/beta/gamma")
    label: Optional[str] = Field(default=None, description="顯示名稱，可選")
    provider: Optional[str] = Field(default=None, description="委員會模型提供方辨識（openai/deepseek/local 等）")
    base_url: Optional[AnyHttpUrl] = Field(default=None, description="覆寫模型請求地址（若 provider 為自定義）")
    model: Optional[str] = Field(default=None, description="模型名稱或部署別名")
    temperature: Optional[float] = Field(default=0.3, ge=0.0, le=2.0, description="採樣溫度")
    weight: Optional[float] = Field(default=1.0, ge=0.0, description="投票權重（two-thirds 模式可忽略）")


class CouncilConfig(BaseModel):
    enabled: bool = Field(default=False, description="是否啟用三模型委員會流程")
    vote_strategy: Literal["two_thirds", "majority", "consensus"] = Field(
        default="two_thirds", description="投票策略（預設需 2/3 通過）"
    )
    models: list[CouncilModelConfig] = Field(default_factory=list, description="委員會模型槽位配置")


class FlowLLMOverride(BaseModel):
    flow: Literal[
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
    provider: Optional[str] = Field(default=None, description="流程專用的模型提供方備註")
    base_url: Optional[AnyHttpUrl] = Field(default=None, description="覆寫該流程的 Base URL")
    model: Optional[str] = Field(default=None, description="覆寫該流程的模型名稱")
    api_key: Optional[str] = Field(default=None, description="覆寫該流程的 API Key，預設沿用通用設定")


class LLMConfigBase(BaseModel):
    llm_provider_url: Optional[AnyHttpUrl] = Field(default=None, description="自定义 LLM 服务地址")
    llm_provider_api_key: Optional[str] = Field(default=None, description="自定义 LLM API Key")
    llm_provider_model: Optional[str] = Field(default=None, description="自定义模型名称")
    embedding_provider: Optional[str] = Field(default=None, description="自定义嵌入模型提供方")
    embedding_base_url: Optional[AnyHttpUrl] = Field(default=None, description="自定义嵌入模型服务地址")
    embedding_api_key: Optional[str] = Field(default=None, description="自定义嵌入模型 API Key")
    embedding_model: Optional[str] = Field(default=None, description="自定义嵌入模型名称")
    rerank_provider: Optional[str] = Field(default=None, description="重排序模型提供方")
    rerank_model: Optional[str] = Field(default=None, description="重排序模型名称或路径")
    council_config: Optional[CouncilConfig] = Field(default=None, description="三模型委員會的模型配置與策略")
    flow_overrides: Optional[List[FlowLLMOverride]] = Field(
        default=None,
        description="為不同流程節點指派專用 LLM",
    )


class LLMConfigCreate(LLMConfigBase):
    pass


class LLMConfigRead(LLMConfigBase):
    user_id: int

    class Config:
        from_attributes = True
