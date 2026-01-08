# app/domain/services/case_generator.py

import logging
from string import Template
from pydantic import ValidationError

from app.core.exceptions import LLMValidationError
from app.domain.models.case_schemas import CaseGenerationRequest, GeneratedCase
from app.domain.services.prompts import SYSTEM_PROMPT
from app.domain.interfaces import LLMProvider, CaseRepository

logger = logging.getLogger(__name__)

class CaseGenerationService:
    """Service for generating and persisting evaluation cases using LLM.
    
    This service orchestrates the case generation workflow:
    1. Format prompts with request parameters
    2. Call LLM provider (agnostic to implementation)
    3. Validate generated case against domain schema
    4. Persist case using repository (agnostic to implementation)
    """
    
    def __init__(self, llm_provider: LLMProvider, case_repo: CaseRepository):
        """Initialize the service with LLM and repository dependencies.
        
        Args:
            llm_provider: LLM provider implementation (agnostic interface)
            case_repo: Case repository implementation (agnostic interface)
        """
        self.llm = llm_provider
        self.repo = case_repo

    async def generate_and_save(self, request: CaseGenerationRequest) -> dict:
        """Generate a case using LLM and save it to the repository.
        
        Args:
            request: Case generation request with parameters
            
        Returns:
            Dictionary containing case ID and content
            
        Raises:
            LLMValidationError: If generated case fails domain validation
        """
        # Format system prompt with request parameters
        formatted_system_prompt = Template(SYSTEM_PROMPT).substitute(
            participant_count=request.participant_count,
            session_duration_minutes=request.session_duration_minutes,
            evaluation_skills=", ".join(request.evaluation_skills)
        )
        user_prompt = f"Tema sugerido: {request.topic}" if request.topic else "Tema: Genera un escenario profesional aleatorio."

        # Call LLM (provider-agnostic)
        logger.info(f"Generating case for skills: {request.evaluation_skills}")
        raw_json = await self.llm.generate(user_prompt, formatted_system_prompt)

        # Validate generated case against domain schema
        try:
            validated_case = GeneratedCase.model_validate(raw_json)
        except ValidationError as ve:
            logger.error(f"Failed to parse LLM output: {ve}")
            raise LLMValidationError(f"Structure validation failed: {ve}")

        # Prepare case content for persistence
        case_content = {
            "title": validated_case.title,
            "description": validated_case.context.project_description,
            "content": validated_case.model_dump()
        }

        # Save case (repository-agnostic)
        new_case = await self.repo.save(case_content)
        
        return {
            "id": new_case.id,
            **case_content
        }