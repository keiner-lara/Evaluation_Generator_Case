from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from app.infra.database.models import EvaluationCase
from app.domain.models.case_schemas import CaseGenerationRequest
from app.domain.services.case_generator import generate_case_content, save_case
from app.infra.database.session import get_session

import logging

from app.core.exceptions import LLMGenerationError, LLMValidationError

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post(
    "/generate-case", 
    status_code=201,
    summary="Generate and Persist Evaluation Case",
    description="""
    Generates a full role-play simulation case using OpenAI.
    
    **Returns**: A downloadable PDF file of the generated case.
    The case is also persisted in the database (JSON).
    """,
    responses={
        201: {
            "description": "Case created successfully. Returns PDF file.",
            "content": {"application/pdf": {}}
        },
        502: {"description": "External LLM Provider Error"},
        500: {"description": "Internal Server Error"}
    }
)
async def generate_evaluation_case(
    request: CaseGenerationRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Generate a new evaluation case and return it as a PDF.
    """
    try:
        logger.info(f"Received case generation request: {request.topic or 'Random Topic'}")
        
        # 1. Generate content
        case_data = await generate_case_content(request)
        
        # 2. Save to DB
        new_case = await save_case(session, case_data)
        logger.info(f"Case generated and saved successfully with ID: {new_case.id}")
        
        # 3. Generate PDF
        try:
            from app.infra.pdf.fpdf_service import generate_case_pdf
            from fastapi import Response
            
            pdf_data = case_data.copy()
            pdf_data["id"] = new_case.id
            
            pdf_bytes = generate_case_pdf(pdf_data)
            
            # Return PDF Response
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f'attachment; filename="case_{new_case.id}.pdf"'
                }
            )
        except Exception as pdf_error:
            logger.error(f"Failed to generate PDF: {pdf_error}", exc_info=True)
            # Fallback: Return the JSON object if PDF generation fails
            # We explicitly allow this to ensure the user gets the data even if the PDF generation crashes
            return new_case
        
    except (LLMGenerationError, LLMValidationError) as e:
        logger.error(f"Generation failed: {e}")
        raise HTTPException(status_code=502, detail=str(e))
        
    except Exception as e:
        logger.error(f"Unexpected system error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal Server Error")