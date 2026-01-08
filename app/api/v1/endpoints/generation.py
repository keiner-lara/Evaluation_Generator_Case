# app/api/v1/endpoints/generation.py

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlmodel.ext.asyncio.session import AsyncSession

# Domain Interfaces & Models
from app.domain.interfaces import PDFGenerator 
from app.domain.models.case_schemas import CaseGenerationRequest

# Infra Implementation
from app.infra.database.session import get_session
from app.infra.external.openai_provider import OpenAIProvider
from app.infra.repositories.case_repo import PostgresCaseRepository
from app.infra.pdf.fpdf_service import FPDFService  
from app.domain.services.case_generator import CaseGenerationService

import logging
from app.core.exceptions import LLMGenerationError, LLMValidationError

# Configure logger
logger = logging.getLogger(__name__)
router = APIRouter()

# --- Dependency Factories ---

def get_case_service(session: AsyncSession = Depends(get_session)) -> CaseGenerationService:
    llm = OpenAIProvider()
    repo = PostgresCaseRepository(session)
    return CaseGenerationService(llm, repo)

def get_pdf_generator() -> PDFGenerator:
    return FPDFService()

# --- Endpoint ---

router.post("/generate-case", status_code=201)
async def generate_evaluation_case(
    request: CaseGenerationRequest,
    service: CaseGenerationService = Depends(get_case_service),
    pdf_generator: PDFGenerator = Depends(get_pdf_generator) 
):
    try:
        # Generate and save case
        result_data = await service.generate_and_save(request)
        
        # Generate PDF from case data
        try:
            pdf_bytes = pdf_generator.generate(result_data)
            
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f'attachment; filename="case_{result_data["id"]}.pdf"'}
            )
        except Exception as e:
            logger.error(f"PDF Gen failed: {e}", exc_info=True)
            return result_data 
        
    except (LLMGenerationError, LLMValidationError) as e:
        logger.error(f"Generation failed: {e}")
        raise HTTPException(status_code=502, detail=str(e))

    except Exception as e:
        logger.error(f"System error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal Server Error")