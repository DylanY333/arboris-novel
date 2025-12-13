import logging
from pathlib import Path
from typing import Optional

from asyncmy.errors import OperationalError as MySQLOperationalError
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import IntegrityError, OperationalError as SAOperationalError
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from ..core.config import settings
from ..core.security import hash_password
from ..models import Prompt, SystemConfig, User
from .base import Base
from .system_config_defaults import SYSTEM_CONFIG_DEFAULTS
from .session import AsyncSessionLocal, engine

logger = logging.getLogger(__name__)


class DatabaseMissingError(RuntimeError):
    """Raised when the target database does not exist."""


async def init_db() -> None:
    """初始化数据库结构并确保默认管理员存在。"""

    await _ensure_database_exists()
    await _apply_schema_upgrades()

    # ---- 第一步：创建所有表结构 ----
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("数据库表结构已初始化")

    # ---- 第二步：确保管理员账号至少存在一个 ----
    async with AsyncSessionLocal() as session:
        admin_exists = await session.execute(select(User).where(User.is_admin.is_(True)))
        if not admin_exists.scalars().first():
            logger.warning("未检测到管理员账号，正在创建默认管理员 ...")
            admin_user = User(
                username=settings.admin_default_username,
                email=settings.admin_default_email,
                hashed_password=hash_password(settings.admin_default_password),
                is_admin=True,
            )

            session.add(admin_user)
            try:
                await session.commit()
                logger.info("默认管理员创建完成：%s", settings.admin_default_username)
            except IntegrityError:
                await session.rollback()
                logger.exception("默认管理员创建失败，可能是并发启动导致，请检查数据库状态")

        # ---- 第三步：同步系统配置到数据库 ----
        for entry in SYSTEM_CONFIG_DEFAULTS:
            value = entry.value_getter(settings)
            if value is None:
                continue
            existing = await session.get(SystemConfig, entry.key)
            if existing:
                if entry.description and existing.description != entry.description:
                    existing.description = entry.description
                continue
            session.add(
                SystemConfig(
                    key=entry.key,
                    value=value,
                    description=entry.description,
                )
            )

        await _ensure_default_prompts(session)

        await session.commit()


async def _ensure_database_exists() -> None:
    """在首次连接前确认数据库存在，针对不同驱动做最小化准备工作。"""
    url = make_url(settings.sqlalchemy_database_uri)

    if url.get_backend_name() == "sqlite":
        # SQLite 采用文件数据库，确保父目录存在即可，无需额外建库语句
        db_path = Path(url.database or "").expanduser()
        if not db_path.is_absolute():
            project_root = Path(__file__).resolve().parents[2]
            db_path = (project_root / db_path).resolve()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return

    if url.get_backend_name() != "mysql":
        return

    database = (url.database or "").strip("/")
    if not database:
        return

    try:
        await _verify_mysql_connection(url, f"应用数据库用户 '{url.username}'")
        return
    except DatabaseMissingError:
        await _create_mysql_database_if_allowed(url, database)
        await _verify_mysql_connection(url, f"应用数据库用户 '{url.username}'")


def _extract_mysql_error_code(exc: Exception) -> Optional[int]:
    """从 SQLAlchemy/asyncmy 异常中提取 MySQL 错误码。"""
    if isinstance(exc, MySQLOperationalError):
        return exc.args[0] if exc.args else None
    if isinstance(exc, SAOperationalError) and isinstance(exc.orig, MySQLOperationalError):
        orig = exc.orig
        return orig.args[0] if orig.args else None
    return None


def _raise_mysql_auth_error(user_label: str) -> None:
    msg = (
        f"MySQL 认证失败（{user_label}）。"
        f" 请确认 MYSQL_USER/MYSQL_PASSWORD 或 MYSQL_ADMIN_* 是否正确，"
        f"主机: {settings.mysql_host}, 端口: {settings.mysql_port}。"
    )
    logger.error(msg)
    raise RuntimeError(msg) from None


async def _verify_mysql_connection(url: URL, user_label: str) -> None:
    """使用给定 URL 检查连通性，遇到 1045/1049 时转换为更友好的异常。"""
    engine_kwargs = {"isolation_level": "AUTOCOMMIT"}
    engine = create_async_engine(url.render_as_string(hide_password=False), **engine_kwargs)
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except (MySQLOperationalError, SAOperationalError) as exc:
        code = _extract_mysql_error_code(exc)
        if code == 1045:
            _raise_mysql_auth_error(user_label)
        if code == 1049:
            raise DatabaseMissingError from exc
        logger.exception("无法连接到 MySQL（用户：%s），错误码：%s", user_label, code)
        raise
    finally:
        await engine.dispose()


async def _create_mysql_database_if_allowed(url: URL, database: str) -> None:
    """在明确提供管理员账号时创建缺失的数据库，否则给出清晰提示。"""
    admin_user = settings.mysql_admin_user
    admin_password = settings.mysql_admin_password
    if not admin_user or not admin_password:
        msg = (
            f"MySQL 数据库 '{database}' 不存在，且未提供 MYSQL_ADMIN_USER/MYSQL_ADMIN_PASSWORD。"
            " 请手动创建数据库或提供管理员凭据以便自动创建。"
        )
        logger.error(msg)
        raise RuntimeError(msg) from None

    admin_url = URL.create(
        drivername=url.drivername,
        username=admin_user,
        password=admin_password,
        host=url.host,
        port=url.port,
        database=None,
        query=url.query,
    )
    admin_engine = create_async_engine(
        admin_url.render_as_string(hide_password=False),
        isolation_level="AUTOCOMMIT",
    )
    try:
        async with admin_engine.begin() as conn:
            await conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{database}`"))
            logger.info("已使用管理员账号确认/创建数据库：%s", database)
    except (MySQLOperationalError, SAOperationalError) as exc:
        code = _extract_mysql_error_code(exc)
        if code == 1045:
            _raise_mysql_auth_error(f"管理员账号 '{admin_user}'")
        logger.exception("使用管理员账号创建数据库 %s 失败，错误码：%s", database, code)
        raise
    finally:
        await admin_engine.dispose()


async def _apply_schema_upgrades() -> None:
    """針對現有資料庫執行輕量級結構升級。"""

    def _sync_schema_updates(sync_conn):
        inspector = inspect(sync_conn)
        statements = []

        if "novel_imports" in inspector.get_table_names():
            columns = {column["name"] for column in inspector.get_columns("novel_imports")}
            if "dimension_status" not in columns:
                if sync_conn.dialect.name == "sqlite":
                    statements.append("ALTER TABLE novel_imports ADD COLUMN dimension_status JSON")
                else:
                    statements.append("ALTER TABLE novel_imports ADD COLUMN dimension_status JSON NULL")

        if "llm_configs" in inspector.get_table_names():
            llm_columns = {column["name"] for column in inspector.get_columns("llm_configs")}

            def add_llm_column(name: str, column_type: str, sqlite_type: str = "TEXT"):
                if name in llm_columns:
                    return
                if sync_conn.dialect.name == "sqlite":
                    statements.append(f"ALTER TABLE llm_configs ADD COLUMN {name} {sqlite_type}")
                else:
                    statements.append(f"ALTER TABLE llm_configs ADD COLUMN {name} {column_type}")

            add_llm_column("llm_provider_url", "TEXT NULL")
            add_llm_column("llm_provider_api_key", "TEXT NULL")
            add_llm_column("llm_provider_model", "TEXT NULL")
            add_llm_column("embedding_provider", "TEXT NULL")
            add_llm_column("embedding_base_url", "TEXT NULL")
            add_llm_column("embedding_api_key", "TEXT NULL")
            add_llm_column("embedding_model", "TEXT NULL")
            add_llm_column("rerank_provider", "TEXT NULL")
            add_llm_column("rerank_model", "TEXT NULL")
            add_llm_column("council_config", "JSON NULL", sqlite_type="JSON")
            add_llm_column("flow_overrides", "JSON NULL", sqlite_type="JSON")

        for statement in statements:
            sync_conn.execute(text(statement))

    async with engine.begin() as conn:
        await conn.run_sync(_sync_schema_updates)


async def _ensure_default_prompts(session: AsyncSession) -> None:
    prompts_dir = Path(__file__).resolve().parents[2] / "prompts"
    if not prompts_dir.is_dir():
        return

    result = await session.execute(select(Prompt.name))
    existing_names = set(result.scalars().all())

    for prompt_file in sorted(prompts_dir.glob("*.md")):
        name = prompt_file.stem
        if name in existing_names:
            continue
        content = prompt_file.read_text(encoding="utf-8")
        session.add(Prompt(name=name, content=content))
