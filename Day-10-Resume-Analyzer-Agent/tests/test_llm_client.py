
import pytest
from unittest.mock import patch, MagicMock

from src.llm.llm_client import LLMClient


def test_unsupported_provider():

    with pytest.raises(ValueError, match="Unsupported LLM provider"):
        LLMClient(provider="unsupported")


def test_empty_prompt_rejected():

    client = LLMClient(provider="ollama")

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        client.generate("")


@patch("src.llm.llm_client.requests.post")
def test_ollama_generation(mock_post):

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": "Resume analysis completed."
    }
    mock_response.raise_for_status.return_value = None

    mock_post.return_value = mock_response

    client = LLMClient(provider="ollama")
    result = client.generate("Analyze this resume.")

    assert result == "Resume analysis completed."


@patch("src.llm.llm_client.requests.post")
def test_ollama_empty_response(mock_post):

    mock_response = MagicMock()
    mock_response.json.return_value = {"response": ""}
    mock_response.raise_for_status.return_value = None

    mock_post.return_value = mock_response

    client = LLMClient(provider="ollama")

    with pytest.raises(ValueError, match="empty response"):
        client.generate("Analyze this resume.")


@patch("src.llm.llm_client.requests.post")
def test_groq_generation(mock_post):

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": "Resume analysis completed."
                }
            }
        ]
    }
    mock_response.raise_for_status.return_value = None

    mock_post.return_value = mock_response

    with patch.dict(
        "os.environ",
        {"GROQ_API_KEY": "test-api-key"}
    ):

        client = LLMClient(provider="groq")
        result = client.generate("Analyze this resume.")

    assert result == "Resume analysis completed."

    request_data = mock_post.call_args.kwargs["json"]

    assert request_data["model"] == "openai/gpt-oss-120b"


def test_missing_groq_api_key():

    with patch.dict("os.environ", {}, clear=True):

        with pytest.raises(ValueError, match="GROQ_API_KEY is missing"):
            LLMClient(provider="groq")
