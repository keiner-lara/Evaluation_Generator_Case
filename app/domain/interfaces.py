# app/domain/interfaces.py

from typing import Protocol, Dict, Any
from app.domain.models.case_schemas import CaseGenerationRequest, GeneratedCase

# Contract for the IA
class LLMProvider(Protocol):
    async def generate(self, prompt: str, system_prompt: str) -> dict:
        """Generate a structured (JSON) response from an LLM."""
        ...

# Contract for the Database
class CaseRepository(Protocol):
    async def save(self, case_data: dict) -> Any:
        """Save the case and return the persisted entity."""
        ...

# Contract for PDF Generation
class PDFGenerator(Protocol):
    def generate(self, case_data: dict) -> bytes:
        """Generate a PDF from the case data and return it as bytes."""
        ...