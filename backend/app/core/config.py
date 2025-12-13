import json
import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import AliasChoices, AnyUrl, Field, HttpUrl, validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url


class Settings(BaseSettings):
    """应用全局配置，所有可调参数集中于此，统一加载自环境变量。"""

    # -------------------- 基础应用配置 --------------------
    app_name: str = Field(default="AI Novel Generator API", description="FastAPI 文档标题")
    environment: str = Field(default="development", description="当前环境标识")
    debug: bool = Field(default=True, description="是否开启调试模式")
    allow_registration: bool = Field(
        default=True,
        env="ALLOW_USER_REGISTRATION",
        description="是否允许用户自助注册",
    )
    # 個人部署默認關閉帳密登入，可用環境變量 DISABLE_AUTH=false 重新開啟
    disable_auth: bool = Field(default=True, env="DISABLE_AUTH", description="关闭登录校验，仅限个人部署使用")
    logging_level: str = Field(
        default="INFO",
        env="LOGGING_LEVEL",
        description="应用日志级别",
    )
    enable_linuxdo_login: bool = Field(
        default=False,
        env="ENABLE_LINUXDO_LOGIN",
        description="是否启用 Linux.do OAuth 登录",
    )

    # -------------------- 安全相关配置 --------------------
    secret_key: str = Field(..., env="SECRET_KEY", description="JWT 加密密钥")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM", description="JWT 加密算法")
    access_token_expire_minutes: int = Field(
        default=60 * 24 * 7,
        env="ACCESS_TOKEN_EXPIRE_MINUTES",
        description="访问令牌过期时间，单位分钟"
    )

    # -------------------- 数据库配置 --------------------
    database_url: Optional[str] = Field(
        default=None,
        env="DATABASE_URL",
        description="完整的数据库连接串，填入后覆盖下方数据库配置"
    )
    db_provider: str = Field(
        default="mysql",
        env="DB_PROVIDER",
        description="数据库类型，仅支持 mysql 或 sqlite"
    )
    mysql_host: str = Field(default="db", env="MYSQL_HOST", description="MySQL 主机名")
    mysql_port: int = Field(default=3306, env="MYSQL_PORT", description="MySQL 端口")
    mysql_user: str = Field(default="arboris", env="MYSQL_USER", description="MySQL 用户名")
    mysql_password: str = Field(default="ChangeMe_Password123", env="MYSQL_PASSWORD", description="MySQL 密码")
    mysql_database: str = Field(default="arboris", env="MYSQL_DATABASE", description="MySQL 数据库名称")
    mysql_admin_user: Optional[str] = Field(default=None, env="MYSQL_ADMIN_USER", description="可选的 MySQL 管理员用户名，用于缺库时自动创建数据库")
    mysql_admin_password: Optional[str] = Field(
        default=None,
        env="MYSQL_ADMIN_PASSWORD",
        description="可选的 MySQL 管理员密码，用于缺库时自动创建数据库",
    )

    # -------------------- 管理员初始化配置 --------------------
    admin_default_username: str = Field(default="admin", env="ADMIN_DEFAULT_USERNAME", description="默认管理员用户名")
    admin_default_password: str = Field(default="ChangeMe123!", env="ADMIN_DEFAULT_PASSWORD", description="默认管理员密码")
    admin_default_email: Optional[str] = Field(default=None, env="ADMIN_DEFAULT_EMAIL", description="默认管理员邮箱")

    # -------------------- LLM 相关配置 --------------------
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY", description="默认的 LLM API Key")
    openai_base_url: Optional[HttpUrl] = Field(
        default="https://api.siliconflow.cn/v1/chat/completions",
        env="OPENAI_API_BASE_URL",
        validation_alias=AliasChoices("OPENAI_API_BASE_URL", "OPENAI_BASE_URL"),
        description="LLM API Base URL",
    )
    openai_model_name: str = Field(default="deepseek-r1", env="OPENAI_MODEL_NAME", description="默认 LLM 模型名称")
    writer_chapter_versions: int = Field(
        default=2,
        ge=1,
        env="WRITER_CHAPTER_VERSION_COUNT",
        validation_alias=AliasChoices("WRITER_CHAPTER_VERSION_COUNT", "WRITER_CHAPTER_VERSIONS"),
        description="每次生成章节的候选版本数量",
    )
    models_root: Optional[str] = Field(
        default=None,
        env="MODELS_ROOT",
        description="本地模型根目錄（未設定時預設為 ~/AI/models，容器存在 /models 時優先使用）",
    )
    embedding_provider: str = Field(
        default="bge_local",
        env="EMBEDDING_PROVIDER",
        description="嵌入模型提供方，支持 openai、ollama 或 bge_local",
    )
    embedding_base_url: Optional[AnyUrl] = Field(
        default=None,
        env="EMBEDDING_BASE_URL",
        description="嵌入模型使用的 Base URL",
    )
    embedding_api_key: Optional[str] = Field(
        default=None,
        env="EMBEDDING_API_KEY",
        description="嵌入模型专用 API Key",
    )
    embedding_model: str = Field(
        default="bge-small-zh-v1.5",
        env="EMBEDDING_MODEL",
        validation_alias=AliasChoices("EMBEDDING_MODEL", "VECTOR_EMBEDDING_MODEL"),
        description="默认的嵌入模型名称",
    )
    embedding_model_vector_size: Optional[int] = Field(
        default=None,
        env="EMBEDDING_MODEL_VECTOR_SIZE",
        description="嵌入向量维度，未配置时将自动检测",
    )
    local_embedding_model: str = Field(
        default="bge-small-zh-v1.5",
        env="LOCAL_EMBEDDING_MODEL",
        description="本地嵌入模型名称或路径（适用于 bge_local 提供方）",
    )
    ollama_embedding_base_url: Optional[AnyUrl] = Field(
        default=None,
        env="OLLAMA_EMBEDDING_BASE_URL",
        description="Ollama 嵌入模型服务地址",
    )
    ollama_embedding_model: str = Field(
        default="nomic-embed-text:latest",
        env="OLLAMA_EMBEDDING_MODEL",
        description="Ollama 嵌入模型名称",
    )
    rerank_provider: Optional[str] = Field(
        default=None,
        env="RERANK_PROVIDER",
        description="重排序模型提供方，支持 local_bge",
    )
    rerank_model: str = Field(
        default="bge-reranker-base",
        env="RERANK_MODEL",
        description="重排序模型名称或路径",
    )
    vector_db_url: Optional[str] = Field(
        default=None,
        env="VECTOR_DB_URL",
        description="libsql 向量库连接地址",
    )
    vector_db_auth_token: Optional[str] = Field(
        default=None,
        env="VECTOR_DB_AUTH_TOKEN",
        description="libsql 访问令牌",
    )
    vector_top_k_chunks: int = Field(
        default=5,
        ge=0,
        env="VECTOR_TOP_K_CHUNKS",
        description="剧情 chunk 检索条数",
    )
    story_engine_model: str = Field(
        default="gpt-4o-mini",
        env="STORY_ENGINE_MODEL",
        description="StoryEngine 使用的默認 LLM 模型",
    )
    story_engine_temperature: float = Field(
        default=0.5,
        env="STORY_ENGINE_TEMPERATURE",
        description="StoryEngine 調用 LLM 的默認 temperature",
    )
    story_engine_max_tokens: Optional[int] = Field(
        default=None,
        env="STORY_ENGINE_MAX_TOKENS",
        description="StoryEngine 調用 LLM 的 max_tokens（可選）",
    )
    vector_top_k_summaries: int = Field(
        default=3,
        ge=0,
        env="VECTOR_TOP_K_SUMMARIES",
        description="章节摘要检索条数",
    )
    vector_chunk_size: int = Field(
        default=480,
        ge=128,
        env="VECTOR_CHUNK_SIZE",
        description="章节分块的目标字数",
    )
    vector_chunk_overlap: int = Field(
        default=120,
        ge=0,
        env="VECTOR_CHUNK_OVERLAP",
        description="章节分块重叠字数",
    )
    extraction_max_chunk_chars: int = Field(
        default=4000,
        ge=512,
        env="EXTRACTION_MAX_CHUNK_CHARS",
        description="小說拆解時單個 chunk 的最大字數上限",
    )
    extraction_chunk_overlap: int = Field(
        default=600,
        ge=0,
        env="EXTRACTION_CHUNK_OVERLAP",
        description="小說拆解 chunk 之間的重疊字數",
    )
    extraction_retry_limit: int = Field(
        default=2,
        ge=0,
        env="EXTRACTION_RETRY_LIMIT",
        description="拆解任務失敗後允許的最大重試次數",
    )
    extraction_retry_delay_seconds: float = Field(
        default=3.0,
        ge=0.0,
        env="EXTRACTION_RETRY_DELAY_SECONDS",
        description="拆解任務重試前的等待秒數",
    )
    extraction_max_concurrency: int = Field(
        default=2,
        ge=1,
        env="EXTRACTION_MAX_CONCURRENCY",
        description="後台拆解任務的最大並行數量",
    )
    # -------------------- 功能開關與 TokenMeter 配置 --------------------
    enable_resource_binder: bool = Field(
        default=True,
        env="ENABLE_RESOURCE_BINDER",
        description="是否啟用 ResourceBinder 資源綁定與 resource_plan API",
    )
    enable_model_council: bool = Field(
        default=True,
        env="ENABLE_MODEL_COUNCIL",
        description="是否啟用三模型委員會流程與相關 API",
    )
    enable_token_meter: bool = Field(
        default=True,
        env="ENABLE_TOKEN_METER",
        description="是否啟用 Token 計量與成本治理模塊",
    )
    context_packet_format: str = Field(
        default="json",
        env="CONTEXT_PACKET_FORMAT",
        description="寫作上下文封包格式（json 或 toon）",
    )
    council_briefing_format: str = Field(
        default="json",
        env="COUNCIL_BRIEFING_FORMAT",
        description="Model Council 簡報封包格式（json 或 toon）",
    )
    token_meter_currency: str = Field(
        default="USD",
        env="TOKEN_METER_CURRENCY",
        description="Token 成本統計的默認幣種",
    )
    token_meter_project_budget: Optional[float] = Field(
        default=None,
        env="TOKEN_METER_PROJECT_BUDGET",
        description="單個專案的預算上限（token_meter_currency），留空表示不限制",
    )
    token_meter_monthly_budget: Optional[float] = Field(
        default=None,
        env="TOKEN_METER_MONTHLY_BUDGET",
        description="全局每月 Token 預算上限（token_meter_currency）",
    )
    token_meter_warn_threshold: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        env="TOKEN_METER_WARN_THRESHOLD",
        description="達到比例後觸發預警（例如 0.8 = 80%）",
    )
    token_meter_critical_threshold: float = Field(
        default=0.95,
        ge=0.0,
        le=1.0,
        env="TOKEN_METER_CRITICAL_THRESHOLD",
        description="達到比例後觸發降級（例如 0.95 = 95%）",
    )
    token_meter_provider_rates: Optional[str] = Field(
        default=None,
        env="TOKEN_METER_PROVIDER_RATES",
        description=(
            "覆蓋預設的 Provider/Model 單價，JSON 形式，例如 "
            '{"openai/gpt-4o-mini":{"prompt":0.00015,"completion":0.0006,"context":128000}}'
        ),
    )
    chunk_parallel_workers: int = Field(
        default=2,
        ge=1,
        env="CHUNK_PARALLEL_WORKERS",
        description="單個拆解任務中 chunk 的併發處理數量",
    )

    # -------------------- Linux.do OAuth 配置 --------------------
    linuxdo_client_id: Optional[str] = Field(default=None, env="LINUXDO_CLIENT_ID", description="Linux.do OAuth Client ID")
    linuxdo_client_secret: Optional[str] = Field(
        default=None, env="LINUXDO_CLIENT_SECRET", description="Linux.do OAuth Client Secret"
    )
    linuxdo_redirect_uri: Optional[HttpUrl] = Field(
        default=None, env="LINUXDO_REDIRECT_URI", description="Linux.do OAuth 回调地址"
    )
    linuxdo_auth_url: Optional[HttpUrl] = Field(
        default=None, env="LINUXDO_AUTH_URL", description="Linux.do OAuth 授权地址"
    )
    linuxdo_token_url: Optional[HttpUrl] = Field(
        default=None, env="LINUXDO_TOKEN_URL", description="Linux.do OAuth Token 获取地址"
    )
    linuxdo_user_info_url: Optional[HttpUrl] = Field(
        default=None, env="LINUXDO_USER_INFO_URL", description="Linux.do 用户信息接口地址"
    )

    # -------------------- 邮件配置 --------------------
    smtp_server: Optional[str] = Field(default=None, env="SMTP_SERVER", description="SMTP 服务地址")
    smtp_port: int = Field(default=587, env="SMTP_PORT", description="SMTP 服务端口")
    smtp_username: Optional[str] = Field(default=None, env="SMTP_USERNAME", description="SMTP 登录用户名")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD", description="SMTP 登录密码")
    email_from: Optional[str] = Field(default=None, env="EMAIL_FROM", description="邮件发送方显示名或邮箱")

    model_config = SettingsConfigDict(
        env_file=("new-backend/.env", ".env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @validator("database_url", pre=True, always=True)
    def _normalize_database_url(cls, value: Optional[str]) -> Optional[str]:
        """当环境变量中提供 DATABASE_URL 时，原样返回，便于自定义。"""
        return value.strip() if isinstance(value, str) and value.strip() else value

    @validator("db_provider", pre=True)
    def _normalize_db_provider(cls, value: Optional[str]) -> str:
        """统一数据库类型大小写，并限制为受支持的驱动。"""
        candidate = (value or "mysql").strip().lower()
        if candidate not in {"mysql", "sqlite"}:
            raise ValueError("DB_PROVIDER 仅支持 mysql 或 sqlite")
        return candidate
    @validator("embedding_provider", pre=True)
    def _normalize_embedding_provider(cls, value: Optional[str]) -> str:
        """限制嵌入模型提供方的取值范围。"""
        candidate = (value or "openai").strip().lower()
        if candidate not in {"openai", "ollama", "bge_local"}:
            raise ValueError("EMBEDDING_PROVIDER 仅支持 openai、ollama 或 bge_local")
        return candidate

    @validator("rerank_provider", pre=True)
    def _normalize_rerank_provider(cls, value: Optional[str]) -> Optional[str]:
        """限制重排序模型提供方，仅在配置时校验。"""
        if value is None:
            return None
        candidate = value.strip().lower()
        if candidate not in {"local_bge"}:
            raise ValueError("RERANK_PROVIDER 仅支持 local_bge 或留空")
        return candidate

    @validator("logging_level", pre=True)
    def _normalize_logging_level(cls, value: Optional[str]) -> str:
        """规范日志级别配置。"""
        candidate = (value or "INFO").strip().upper()
        valid_levels = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"}
        if candidate not in valid_levels:
            raise ValueError("LOGGING_LEVEL 仅支持 CRITICAL/ERROR/WARNING/INFO/DEBUG/NOTSET")
        return candidate

    @validator("context_packet_format", pre=True)
    def _normalize_context_format(cls, value: Optional[str]) -> str:
        candidate = (value or "json").strip().lower()
        if candidate not in {"json", "toon"}:
            raise ValueError("CONTEXT_PACKET_FORMAT 僅支援 json 或 toon")
        return candidate

    @validator("council_briefing_format", pre=True)
    def _normalize_council_format(cls, value: Optional[str]) -> str:
        candidate = (value or "json").strip().lower()
        if candidate not in {"json", "toon"}:
            raise ValueError("COUNCIL_BRIEFING_FORMAT 僅支援 json 或 toon")
        return candidate

    @property
    def resolved_models_root(self) -> Path:
        """解析本地模型根目錄，優先環境變量，其次容器默認 /models，最後回退到 ~/AI/models。"""
        if self.models_root:
            root = Path(self.models_root).expanduser()
        else:
            container_root = Path("/models")
            root = container_root if container_root.exists() else Path.home() / "AI" / "models"
        if not root.is_absolute():
            root = root.resolve()
        return root

    def resolve_model_path(self, value: Optional[str]) -> Optional[str]:
        """將相對模型名稱拼接到 models_root，絕對路徑與 URL 則原樣返回。"""
        if not value:
            return value
        if isinstance(value, str) and (value.startswith("http://") or value.startswith("https://")):
            return value
        candidate = Path(value).expanduser()
        if candidate.is_absolute():
            return str(candidate)
        return str((self.resolved_models_root / candidate).resolve())

    @property
    def embedding_model_path(self) -> Optional[str]:
        """bge_local 時返回經 models_root 拼接的模型路徑，其他提供方保持原值。"""
        if self.embedding_provider == "bge_local":
            return self.resolve_model_path(self.embedding_model)
        return self.embedding_model

    @property
    def local_embedding_model_path(self) -> Optional[str]:
        """始終將本地嵌入模型解析為絕對路徑。"""
        return self.resolve_model_path(self.local_embedding_model)

    @property
    def rerank_model_path(self) -> Optional[str]:
        """將重排序模型解析為絕對路徑，便於本地模型載入；純名稱則保持原樣。"""
        model = self.rerank_model
        if not model:
            return model
        if model.startswith(("~", "/", ".")) or "/" in model:
            return self.resolve_model_path(model)
        return model

    @property
    def sqlalchemy_database_uri(self) -> str:
        """生成 SQLAlchemy 兼容的异步连接串，优先使用 DB_PROVIDER + MYSQL_* 组合。"""
        if self.db_provider == "sqlite":
            return self._build_sqlite_uri()

        if self.db_provider == "mysql":
            try:
                return self._build_mysql_uri()
            except ValueError as exc:
                # 如果 MYSQL_* 配置不完整，尝试使用 DATABASE_URL 作为兜底
                if self.database_url:
                    return self._normalize_database_url_value(self.database_url)
                raise ValueError(
                    f"DB_PROVIDER=mysql 但缺少必要的 MYSQL_* 配置，且未提供 DATABASE_URL 兜底：{exc}"
                ) from exc

        if self.database_url:
            return self._normalize_database_url_value(self.database_url)

        raise ValueError("DB_PROVIDER 仅支持 mysql 或 sqlite，或提供 DATABASE_URL 作为回退")

    def _normalize_database_url_value(self, raw_url: str) -> str:
        """标准化自定义 DATABASE_URL，移除多余斜杠并显式呈现密码。"""
        url = make_url(raw_url)
        database = (url.database or "").strip("/")
        normalized = URL.create(
            drivername=url.drivername,
            username=url.username,
            password=url.password,
            host=url.host,
            port=url.port,
            database=database or None,
            query=url.query,
        )
        return normalized.render_as_string(hide_password=False)

    def _build_mysql_uri(self) -> str:
        """根据 MYSQL_* 环境变量拼接 MySQL 异步连接串。"""
        from urllib.parse import quote_plus

        database = (self.mysql_database or "").strip("/")
        required_mysql_parts = {
            "MYSQL_HOST": self.mysql_host,
            "MYSQL_PORT": self.mysql_port,
            "MYSQL_USER": self.mysql_user,
            "MYSQL_DATABASE": database,
            "MYSQL_PASSWORD": self.mysql_password,
        }
        missing = [
            name
            for name, value in required_mysql_parts.items()
            if value is None
            or (isinstance(value, str) and not value.strip())
            or (isinstance(value, int) and value <= 0)
        ]
        if missing:
            raise ValueError(f"缺少 MySQL 配置：{', '.join(missing)}，请补充或改用 DATABASE_URL")

        encoded_password = quote_plus(str(self.mysql_password))
        return (
            f"mysql+asyncmy://{self.mysql_user}:{encoded_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{database}"
        )

    def _build_sqlite_uri(self) -> str:
        """固定使用 storage/arboris.db，并转换为绝对路径以避免运行目录差异。"""
        project_root = Path(__file__).resolve().parents[2]
        db_path = (project_root / "storage" / "arboris.db").resolve()
        return f"sqlite+aiosqlite:///{db_path}"

    @property
    def is_sqlite_backend(self) -> bool:
        """辅助属性：判断当前连接串是否指向 SQLite，用于差异化初始化流程。"""
        return make_url(self.sqlalchemy_database_uri).get_backend_name() == "sqlite"

    @property
    def vector_store_enabled(self) -> bool:
        """是否已经配置向量库，用于在业务逻辑中快速判断。"""
        return bool(self.vector_db_url)

    @property
    def rerank_enabled(self) -> bool:
        """重排序是否启用。"""
        return bool(self.rerank_provider)

    @property
    def token_meter_rates(self) -> dict[str, dict[str, float]]:
        """Provider/Model 定價表，用於 TokenMeterService。"""
        if self.token_meter_provider_rates:
            try:
                parsed = json.loads(self.token_meter_provider_rates)
            except json.JSONDecodeError as exc:
                raise ValueError("TOKEN_METER_PROVIDER_RATES 必須為合法 JSON") from exc
            if not isinstance(parsed, dict):
                raise ValueError("TOKEN_METER_PROVIDER_RATES 需要提供對象字典")
            return parsed
        return self._default_token_meter_rate_map()

    @staticmethod
    def _default_token_meter_rate_map() -> dict[str, dict[str, float]]:
        """內建常用模型單價（USD / 1K tokens）。"""
        return {
            "openai/gpt-4o-mini": {"prompt": 0.00015, "completion": 0.0006, "context": 128000},
            "openai/gpt-4.1-mini": {"prompt": 0.0003, "completion": 0.0006, "context": 128000},
            "anthropic/claude-3-haiku": {"prompt": 0.00025, "completion": 0.00125, "context": 200000},
            "anthropic/claude-3-sonnet": {"prompt": 0.003, "completion": 0.015, "context": 200000},
            "deepseek/deepseek-chat": {"prompt": 0.00014, "completion": 0.00028, "context": 64000},
            "deepseek/deepseek-reasoner": {"prompt": 0.00055, "completion": 0.0011, "context": 64000},
            "local/ollama": {"prompt": 0.0, "completion": 0.0, "context": 32768},
        }

    @property
    def token_meter_rates(self) -> dict[str, dict[str, float]]:
        """Provider/Model 定價表，用於 TokenMeterService。"""
        if self.token_meter_provider_rates:
            try:
                parsed = json.loads(self.token_meter_provider_rates)
            except json.JSONDecodeError as exc:
                raise ValueError("TOKEN_METER_PROVIDER_RATES 必須為合法 JSON") from exc
            if not isinstance(parsed, dict):
                raise ValueError("TOKEN_METER_PROVIDER_RATES 需要提供對象字典")
            return parsed
        return self._default_token_meter_rate_map()

    @staticmethod
    def _default_token_meter_rate_map() -> dict[str, dict[str, float]]:
        """內建的常用模型單價，單位：USD/1K tokens。"""
        return {
            "openai/gpt-4o-mini": {"prompt": 0.00015, "completion": 0.0006, "context": 128000},
            "openai/gpt-4.1-mini": {"prompt": 0.0003, "completion": 0.0006, "context": 128000},
            "anthropic/claude-3-haiku": {"prompt": 0.00025, "completion": 0.00125, "context": 200000},
            "anthropic/claude-3-sonnet": {"prompt": 0.003, "completion": 0.015, "context": 200000},
            "deepseek/deepseek-chat": {"prompt": 0.00014, "completion": 0.00028, "context": 64000},
            "deepseek/deepseek-reasoner": {"prompt": 0.00055, "completion": 0.0011, "context": 64000},
            "local/ollama": {"prompt": 0.0, "completion": 0.0, "context": 32768},
        }


@lru_cache
def get_settings() -> Settings:
    """使用 LRU 缓存确保配置只初始化一次，减少 IO 与解析开销。"""
    return Settings()


settings = get_settings()
