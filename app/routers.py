from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import EvaluationCase
from app.schemas import CaseGenerationRequest
from app.services import generate_case_content, save_case
from app.database import get_session

router = APIRouter()

@router.post("/generate-case", response_model=EvaluationCase)
async def generate_evaluation_case(
    request: CaseGenerationRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Generate a new evaluation case based on a topic and difficulty.
    This endpoint calls ChatGPT via API and saves the result to the database.
    """
    try:
        # 1. Generate content
        case_data = await generate_case_content(request)
        
        # 2. Save to DB
        new_case = await save_case(session, case_data)
        
        return new_case
    except Exception as e:
        # Log the error in production
        print(f"Error generating case: {e}")
        raise HTTPException(status_code=500, detail=str(e))