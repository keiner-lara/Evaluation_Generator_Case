import openai
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import EvaluationCase
from app.schemas import CaseGenerationRequest, GeneratedCase
from app.config import settings
from app.prompts import SYSTEM_PROMPT
import json

# Configure OpenAI
# In v1 it's generic client, we will initialize in the function or globally.

async def generate_case_content(request: CaseGenerationRequest) -> dict:
    """
    Generate the evaluation case content using OpenAI API.
    """
    client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    # Format system prompt with request parameters
    formatted_system_prompt = SYSTEM_PROMPT.format(
        participant_count=request.participant_count,
        session_duration_minutes=request.session_duration_minutes,
        evaluation_skills=", ".join(request.evaluation_skills)
    )

    user_prompt = f"Tema sugerido: {request.topic}" if request.topic else "Tema: Genera un escenario profesional aleatorio y desafiante."

    try:
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": formatted_system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from OpenAI")
            
        parsed_content = json.loads(content)
        
        # Validate against the Pydantic schema
        validated_case = GeneratedCase.model_validate(parsed_content)

        # Map to EvaluationCase structure
        return {
            "title": validated_case.title,
            "description": validated_case.context.project_description,
            "content": validated_case.model_dump()
        }

    except Exception as e:
        print(f"OpenAI API Error: {e}")
        # Fallback or re-raise. For now, re-raising to be handled by router.
        raise e

async def save_case(session: AsyncSession, case_data: dict) -> EvaluationCase:
    """
    Persist the generated case into the database.
    """
    db_case = EvaluationCase(**case_data)
    session.add(db_case)
    await session.commit()
    await session.refresh(db_case)
    return db_case