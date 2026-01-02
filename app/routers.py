from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import EvaluationCase
from app.schemas import CaseGenerationRequest
from app.services import generate_case_content, save_case
from app.database import get_session

import logging

from app.exceptions import LLMGenerationError, LLMValidationError

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post(
    "/generate-case", 
    response_model=EvaluationCase,
    status_code=201,
    summary="Generate and Persist Evaluation Case",
    description="""
    Generates a full role-play simulation case using OpenAI based on provided skills and topic.
    
    The process involves:
    1.  **Prompt construction**: Integrating skills, duration, and participant count.
    2.  **LLM Generation**: Calling OpenAI API for structured JSON output.
    3.  **Validation**: Strict Pydantic parsing of the generated content.
    4.  **Persistence**: Saving the validated case to the PostgreSQL database.
    """,
    response_description="The fully generated and persisted evaluation case.",
    responses={
        502: {"description": "External LLM Provider Error or Invalid Output"},
        500: {"description": "Internal Server Error"}
    }
)
async def generate_evaluation_case(
    request: CaseGenerationRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Generate a new evaluation case based on a topic and skills.
    This endpoint calls ChatGPT via API and saves the result to the database.
    """
    try:
        logger.info(f"Received case generation request: {request.topic or 'Random Topic'}")
        
        # 1. Generate content
        case_data = await generate_case_content(request)
        
        # 2. Save to DB
        new_case = await save_case(session, case_data)
        logger.info(f"Case generated and saved successfully with ID: {new_case.id}")
        
        return new_case
        
    except (LLMGenerationError, LLMValidationError) as e:
        logger.error(f"Generation failed: {e}")
        # 502 Bad Gateway is appropriate when an upstream service (OpenAI) fails sent valid data
        raise HTTPException(status_code=502, detail=str(e))
        
    except Exception as e:
        # Log the error in production
        logger.error(f"Unexpected system error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal Server Error")