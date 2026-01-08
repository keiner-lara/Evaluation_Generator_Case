# app/infra/external/openai_provider.py

import json
import logging
import openai
from app.core.config import settings
from app.core.exceptions import LLMGenerationError
from app.domain.interfaces import LLMProvider

logger = logging.getLogger(__name__)

class OpenAIProvider(LLMProvider):
    def __init__(self):
        self.client = openai.AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            timeout=settings.OPENAI_TIMEOUT
        )
        self.model = settings.OPENAI_MODEL

    async def generate(self, prompt: str, system_prompt: str) -> dict:
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if not content:
                raise LLMGenerationError("Received empty response from OpenAI")
                
            return json.loads(content)

        except openai.APIError as e:
            logger.error(f"OpenAI API Error: {e}", exc_info=True)
            raise LLMGenerationError(f"LLM Provider Error: {e}")
        except json.JSONDecodeError as e:
            raise LLMGenerationError(f"Failed to decode JSON: {e}")