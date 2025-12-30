import openai
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import EvaluationCase, PromptRequest
from app.config import settings
import json

# Configure OpenAI
# openai.api_key = settings.OPENAI_API_KEY 
# In v1 it's generic client, we will initialize in the function or globally.

async def generate_case_content(request: PromptRequest) -> dict:
    """
    Placeholder for ChatGPT API interaction.
    """
    client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    # This is where the prompt logic will go later.
    # system_prompt = "..."
    # user_prompt = f"Generate a case about {request.topic}..."
    
    # response = await client.chat.completions.create(...)
    
    # Mock response for initial setup
    return {
        "title": f"Evaluación Técnica: {request.topic}",
        "description": f"Caso de prueba generado para validar conocimientos en {request.topic}",
        "difficulty": request.difficulty,
        "content": {
            "context": "Un cliente necesita una arquitectura escalable...",
            "roles": {"user": "Arquitecto", "system": "Evaluador"},
            "phases": ["Diseño", "Implementación", "Optimización"]
        }
    }

async def save_case(session: AsyncSession, case_data: dict) -> EvaluationCase:
    """
    Persist the generated case into the database.
    """
    db_case = EvaluationCase(**case_data)
    session.add(db_case)
    await session.commit()
    await session.refresh(db_case)
    return db_case