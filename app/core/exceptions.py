class AppError(Exception):
    """Base category for application errors."""
    pass

class LLMGenerationError(AppError):
    """Raised when the LLM provider (OpenAI) fails to respond or returns an error."""
    pass

class LLMValidationError(AppError):
    """Raised when the LLM output fails to parse into the expected schema."""
    pass