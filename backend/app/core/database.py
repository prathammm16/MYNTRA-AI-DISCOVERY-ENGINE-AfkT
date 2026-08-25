from typing import AsyncGenerator, Dict, Any
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
from app.core.config import settings
from app.core.logging import logger


class Base(AsyncAttrs, DeclarativeBase):
    """Base declarative class for all SQLAlchemy models."""
    pass


# Create Async SQLAlchemy Engine with connection pooling settings
engine_kwargs: Dict[str, Any] = {
    "echo": False,
    "future": True,
}

if "sqlite" in settings.DATABASE_URL:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_size"] = 10
    engine_kwargs["max_overflow"] = 20
    engine_kwargs["pool_pre_ping"] = True

engine = create_async_engine(settings.DATABASE_URL, **engine_kwargs)

# Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for obtaining an asynchronous database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()


async def check_db_connectivity() -> Dict[str, Any]:
    """Verify active database connectivity and return status."""
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            scalar = result.scalar()
            if scalar == 1:
                return {
                    "connected": True,
                    "database_dialect": engine.dialect.name,
                    "error": None
                }
            return {
                "connected": False,
                "database_dialect": engine.dialect.name,
                "error": "Unexpected query return value"
            }
    except Exception as e:
        logger.warning(f"Database connectivity check failed: {str(e)}")
        return {
            "connected": False,
            "database_dialect": engine.dialect.name if hasattr(engine, "dialect") else "unknown",
            "error": str(e)
        }


async def init_db() -> None:
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database schema initialized successfully.")
