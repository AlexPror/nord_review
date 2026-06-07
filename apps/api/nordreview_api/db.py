from collections.abc import AsyncGenerator
from pathlib import Path

from fastapi import Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from nordreview_api.config import Settings
from nordreview_api.models import Base

_API_ROOT = Path(__file__).resolve().parent.parent


def _resolve_database_url(url: str) -> str:
    if url.startswith("sqlite+") and ":///" in url:
        path_part = url.split(":///", 1)[1]
        if path_part.startswith("./") or (not path_part.startswith("/") and ":" not in path_part[:3]):
            abs_path = (_API_ROOT / path_part.removeprefix("./")).resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite+aiosqlite:///{abs_path.as_posix()}"
    return url


def create_engine(settings: Settings) -> AsyncEngine:
    url = _resolve_database_url(settings.database_url)
    connect_args: dict = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_async_engine(url, pool_pre_ping=True, connect_args=connect_args)


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def init_db(engine: AsyncEngine) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def check_db(engine: AsyncEngine) -> bool:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def get_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with factory() as session:
        yield session
