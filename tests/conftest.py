import pytest
from unittest.mock import MagicMock, patch
import os

# Set dummy environment variables before any imports
os.environ["GEMINI_API_KEY"] = "mock-key"
os.environ["GEMINI_MODEL"] = "mock-model"

@pytest.fixture
def mock_llm_response():
    """Fixture to mock LLM response."""
    mock_llm = MagicMock()
    mock_response = MagicMock()
    mock_response.content = "Mocked LLM Response"
    mock_response.text = "Mocked LLM Response"
    mock_llm.invoke.return_value = mock_response
    return mock_llm

@pytest.fixture(autouse=True)
def setup_mocks(mock_llm_response):
    """Setup global mocks for tests."""
    # Patch create_llm in both possible locations
    with patch("backend.utils.gemini_client.create_llm", return_value=mock_llm_response), \
         patch("backend.agents.base_agent.create_llm", return_value=mock_llm_response):
        yield
