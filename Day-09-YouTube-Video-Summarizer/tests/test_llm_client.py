import pytest
from unittest.mock import Mock, patch

from src.llm.llm_client import LLMClient

@pytest.fixture
def ollama_client():
    with patch.object(LLMClient, "_initialize_ollama"):
        client = LLMClient(provider="ollama")
        client.client = Mock()
        return client

@pytest.fixture
def gemini_client():
    with patch.object(LLMClient, "_initialize_gemini"):
        client = LLMClient(provider="gemini")
        client.client = Mock()
        return client

def test_unsupported_provider():
    with pytest.raises(ValueError, match="Unsupported"):
        LLMClient(provider="unknown")

def test_empty_prompt_rejected(ollama_client):
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        ollama_client.generate("   ")

    ollama_client.client.generate.assert_not_called()

def test_ollama_generation(ollama_client):
    ollama_client.client.generate.return_value.response = (
        "  Video summary  "
    )

    result = ollama_client.generate("Summarize this video.")

    assert result == "Video summary"

def test_ollama_json_mode(ollama_client):
    ollama_client.client.generate.return_value.response = (
        '{"summary": "A Python tutorial"}'
    )

    ollama_client.generate("Summarize.", json_mode=True)

    kwargs = ollama_client.client.generate.call_args.kwargs
    assert kwargs["format"] == "json"

def test_gemini_generation(gemini_client):
    gemini_client.client.models.generate_content.return_value.text = (
        "Video summary"
    )

    result = gemini_client.generate("Summarize this video.")

    assert result == "Video summary"

def test_gemini_json_mode(gemini_client):
    gemini_client.client.models.generate_content.return_value.text = (
        '{"summary": "A Python tutorial"}'
    )

    gemini_client.generate("Summarize.", json_mode=True)

    kwargs = (
        gemini_client.client.models.generate_content.call_args.kwargs
    )
    assert kwargs["config"]["response_mime_type"] == "application/json"

def test_empty_llm_response(ollama_client):
    ollama_client.client.generate.return_value.response = ""

    with pytest.raises(RuntimeError, match="empty response"):
        ollama_client.generate("Summarize.")

def test_provider_failure(ollama_client):
    ollama_client.client.generate.side_effect = RuntimeError(
        "Server unavailable"
    )

    with pytest.raises(RuntimeError, match="Server unavailable"):
        ollama_client.generate("Summarize.")