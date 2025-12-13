import asyncio
from pathlib import Path
import sys

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import create_async_engine

CURRENT_DIR = Path(__file__).resolve().parent
BACKEND_ROOT = CURRENT_DIR.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import settings
from app.db.base import Base


async def migrate() -> None:
    project_root = BACKEND_ROOT.parent
    sqlite_path = project_root / "backend" / "storage" / "arboris.db"
    if not sqlite_path.exists():
        raise FileNotFoundError(f"SQLite database not found: {sqlite_path}")

    sqlite_url = f"sqlite+aiosqlite:///{sqlite_path}"
    mysql_url = settings.sqlalchemy_database_uri

    sqlite_engine = create_async_engine(sqlite_url)
    mysql_engine = create_async_engine(mysql_url)

    async with mysql_engine.begin() as mysql_conn:
        await mysql_conn.run_sync(Base.metadata.create_all)

    async with sqlite_engine.begin() as sqlite_conn, mysql_engine.begin() as mysql_conn:
        await mysql_conn.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for table in Base.metadata.sorted_tables:
            result = await sqlite_conn.execute(select(table))
            rows = [dict(row) for row in result.mappings()]
            await mysql_conn.execute(table.delete())
            if rows:
                await mysql_conn.execute(table.insert(), rows)
        await mysql_conn.execute(text("SET FOREIGN_KEY_CHECKS=1"))

    await sqlite_engine.dispose()
    await mysql_engine.dispose()


if __name__ == "__main__":
    asyncio.run(migrate())
