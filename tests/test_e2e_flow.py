import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_generate_case_success(async_client: AsyncClient, mock_openai):
    """
    Test the full flow: Input -> Validation -> Mock LLM -> Persistence -> Output.
    """
    # 1. Define valid input
    payload = {
        "topic": "Microservices Migration",
        "evaluation_skills": ["Architecture Design", "Negotiation"],
        "participant_count": 4,
        "session_duration_minutes": 90
    }

    # 2. Call the endpoint
    response = await async_client.post("/api/v1/generate-case", json=payload)

    # 3. Assertions
    assert response.status_code == 201
    data = response.json()
    
    # Check Persistence (ID should be present and valid)
    assert "id" in data
    assert isinstance(data["id"], int)
    
    # Check Content Mapping (Mocked Data)
    assert data["title"] == "Test Case: Crisis Management"
    assert data["content"]["context"]["company_name"] == "TechCorp"
    
@pytest.mark.asyncio
async def test_generate_case_validation_error(async_client: AsyncClient):
    """
    Test that invalid inputs (e.g. 0 participants) trigger 422.
    """
    payload = {
        "topic": "Invalid Case",
        "evaluation_skills": [], # Empty list violates min_length=1
        "participant_count": 0,  # Violates ge=1
        "session_duration_minutes": 5 # Violates ge=15
    }
    
    response = await async_client.post("/api/v1/generate-case", json=payload)
    
    assert response.status_code == 422
    errors = response.json()["detail"]
    
    # Check specific errors are present
    error_locs = [e["loc"][-1] for e in errors]
    assert "evaluation_skills" in error_locs
    assert "participant_count" in error_locs