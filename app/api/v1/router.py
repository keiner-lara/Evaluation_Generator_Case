# app/api/v1/router.py
from fastapi import APIRouter
from app.api.v1.endpoints import generation

api_router = APIRouter()

# Include the generation router with appropriate tags
api_router.include_router(generation.router, tags=["Case Generation"])