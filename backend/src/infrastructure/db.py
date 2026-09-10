from typing import TYPE_CHECKING

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import config

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncEngine

    from src.config import DatabaseConfig


def new_engine(db_config: "DatabaseConfig") -> "AsyncEngine":
    return create_async_engine(
        url=config.db.async_url,
        echo=config.db.sqla.echo,
        pool_size=config.db.sqla.poolsize,
        max_overflow=config.db.sqla.max_overflow,
    )


def new_async_session_maker(
    async_engine: "AsyncEngine",
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
