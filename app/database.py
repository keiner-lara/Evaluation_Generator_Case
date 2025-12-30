from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import settings

# Note: Ensure your DATABASE_URL starts with postgresql+asyncpg://
engine = create_async_engine(
    settings.DATABASE_URL, 
    echo=True, 
    future=True
)

async def get_session() -> AsyncSession:
    async_session = sessionmaker(
        engine, 
        class_=AsyncSession, 
        expire_on_commit=False
    )
    async with async_session() as session:
        yield session