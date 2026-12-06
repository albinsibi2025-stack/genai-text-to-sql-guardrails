
from unittest.mock import MagicMock, patch

import pytest

from src.generation.ollama_client import OllamaClient
from src.models.sql_response import SQLResponse


@pytest.fixture
def client():
    """Create an Ollama client for testing."""
    with patch(
        "src.generation.ollama_client.OpenAI"
    ), patch(
        "src.generation.ollama_client.instructor.from_openai"
    ):
        return OllamaClient()


def test_generate_returns_structured_sql(client):
    """Return SQL from the Instructor response."""

    expected_sql = "SELECT * FROM customers"

    mock_response = SQLResponse(sql=expected_sql)

    client.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    result = client.generate("Show all customers")

    assert result == expected_sql


def test_generate_strips_sql_whitespace(client):
    """Remove surrounding whitespace from generated SQL."""

    mock_response = SQLResponse(
        sql="  SELECT * FROM customers  "
    )

    client.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    result = client.generate("Show all customers")

    assert result == "SELECT * FROM customers"


def test_generate_rejects_empty_prompt(client):
    """Reject empty prompts."""

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        client.generate("")


def test_generate_rejects_whitespace_prompt(client):
    """Reject whitespace-only prompts."""

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        client.generate("   ")


def test_generate_handles_api_errors(client):
    """Wrap errors from the Instructor client."""

    client.client.chat.completions.create = MagicMock(
        side_effect=Exception("Connection failed")
    )

    with pytest.raises(
        RuntimeError,
        match="Ollama structured generation failed",
    ):
        client.generate("Show all customers")
