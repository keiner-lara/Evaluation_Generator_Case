import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch
from app.main import app
import json

# Sample Mock Response matching GeneratedCase schema
MOCK_CASE_JSON = {
    "title": "Test Case: Crisis Management",
    "context": {
        "company_name": "TechCorp",
        "project_name": "Phoenix",
        "project_description": "Critical system failure simulation.",
        "technical_requirements": ["AWS", "Kubernetes"]
    },
    "roles": [
        {
            "role_name": "Backend Lead",
            "public_profile": "Senior Java Dev",
            "behavioral_focus": "Analytical",
            "private_instruction": "Take charge.",
            "tech_skills": ["Java", "Spring"]
        }
    ],
    "timeline": [
        {
            "phase_name": "Phase 1",
            "description": "Initial Alert",
            "communication_message": "Server down!",
            "pressure_element": "Time sensitive",
            "duration_minutes": 15
        }
    ],
    "evaluation_guide": {
        "behaviors_to_observe": ["Leadership"],
        "key_moments": ["Decision making"]
    }
}

@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

@pytest.fixture
def mock_openai():
    with patch("app.services.openai.AsyncOpenAI") as mock_class:
        mock_client = mock_class.return_value
        
        # Mock the response object
        mock_response = AsyncMock()
        mock_message = AsyncMock()
        mock_message.content = json.dumps(MOCK_CASE_JSON)
        mock_response.choices = [type('obj', (object,), {'message': mock_message})]
        
        # chain: client.chat.completions.create -> AsyncMock returning mock_response
        # This ensures 'await client.chat.completions.create()' works
        mock_create = AsyncMock(return_value=mock_response)
        mock_client.chat.completions.create = mock_create
        
        yield mock_client