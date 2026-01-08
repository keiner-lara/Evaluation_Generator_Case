import json
import logging
from pydantic import ValidationError
import openai
from string import Template
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings
from app.core.exceptions import LLMGenerationError, LLMValidationError
from app.infra.database.models import EvaluationCase
from app.domain.services.prompts import SYSTEM_PROMPT
from app.domain.models.case_schemas import CaseGenerationRequest, GeneratedCase

# Configure Logger
logger = logging.getLogger(__name__)

async def generate_case_content(request: CaseGenerationRequest) -> dict:
    """
    Generate the evaluation case content using OpenAI API.
    Raises:
        LLMGenerationError: If OpenAI API fails.
        LLMValidationError: If the output cannot be parsed/validated.
    """
    client = openai.AsyncOpenAI(
        api_key=settings.OPENAI_API_KEY,
        timeout=settings.OPENAI_TIMEOUT
    )
    
    # Format system prompt with request parameters
    formatted_system_prompt = Template(SYSTEM_PROMPT).substitute(
        participant_count=request.participant_count,
        session_duration_minutes=request.session_duration_minutes,
        evaluation_skills=", ".join(request.evaluation_skills)
    )

    user_prompt = f"Tema sugerido: {request.topic}" if request.topic else "Tema: Genera un escenario profesional aleatorio y desafiante."

    try:
        logger.info(f"Generating case for skills: {request.evaluation_skills}")
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": formatted_system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            logger.error("Received empty response from OpenAI")
            raise LLMGenerationError("Received empty response from LLM provider.")
            
        try:
            parsed_content = json.loads(content)
            # Validate against the Pydantic schema
            validated_case = GeneratedCase.model_validate(parsed_content)
        except (json.JSONDecodeError, ValidationError) as ve:
            logger.error(f"Failed to parse LLM output: {ve}", exc_info=True)
            raise LLMValidationError(f"LLM output did not match expected schema: {ve}")

        # Map to EvaluationCase structure
        return {
            "title": validated_case.title,
            "description": validated_case.context.project_description,
            "content": validated_case.model_dump(),
            "evaluation_skills": request.evaluation_skills,
            "participant_count": request.participant_count,
            "session_duration": request.session_duration_minutes,
            "topic": request.topic or "Tema libre"
        }

    except openai.APIError as e:
        logger.error(f"OpenAI API Error: {e}", exc_info=True)
        raise LLMGenerationError(f"LLM Provider Error: {e}")
    except (LLMGenerationError, LLMValidationError):
        raise
    except Exception as e:
        logger.error(f"Unexpected error in generation service: {e}", exc_info=True)
        raise LLMGenerationError(f"Unexpected error during case generation: {e}")

async def save_case(session: AsyncSession, case_data: dict) -> EvaluationCase:
    """
    Persist the generated case into the database.
    """
    db_case = EvaluationCase(**case_data)
    session.add(db_case)
    await session.commit()
    await session.refresh(db_case)
    return db_case