from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import router
from app.database import engine
from sqlmodel import SQLModel

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (simplest way for Sprint 1)
    # In production, use Alembic migrations.
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield

app = FastAPI(
    title="Evaluation Case Generator", 
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(router, prefix="/api/v1", tags=["Evaluation Cases"])

@app.get("/")
async def root():
    return {"message": "Evaluation Case Generation Microservice active"}

@app.get("/health")
async def health():
    return {"status": "ok"}