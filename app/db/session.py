from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Create async engine
engine_async = create_async_engine(
    settings.DATABASE_URL,
    future=True,
    echo=False
)

# Create async session factory
AsyncSessionLocal = sessionmaker(
    bind=engine_async,
    class_=AsyncSession,
    expire_on_commit=False
)

# Dependency for FastAPI routes
async def get_db_session():
    async with AsyncSessionLocal() as session:
        yield session
