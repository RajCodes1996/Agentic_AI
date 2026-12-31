
import pytest
from unittest.mock import Mock, patch

from src.llm.llm_client import LLMClient

@pytest.fixture
def client():
    return LLMClient(
        model="qwen2.5:0.5b",
        base_url="http://localhost:11434",
        timeout=30,
    )

def test_client_initialization(client):
    assert client.model == "qwen2.5:0.5b"
    assert client.timeout == 30

def test_custom_base_url():
    client = LLMClient(base_url="http://example.com/")
    assert client.base_url == "http://example.com"

def test_invalid_model():
    with pytest.raises(ValueError):
        LLMClient(model="")

def test_invalid_timeout():
    with pytest.raises(ValueError):
        LLMClient(timeout=0)

def test_empty_prompt(client):
    with pytest.raises(ValueError):
        client.generate("")

def test_invalid_temperature(client):
    with pytest.raises(ValueError):
        client.generate("Hello", temperature=3)

def test_invalid_max_tokens(client):
    with pytest.raises(ValueError):
        client.generate("Hello", max_tokens=0)

@patch("src.llm.llm_client.requests.post")
def test_successful_generation(mock_post, client):
    mock_response = Mock()
    mock_response.json.return_value = {
        "response": "Multi-agent orchestration is powerful."
    }

    mock_post.return_value = mock_response

    result = client.generate("Explain multi-agent systems.")

    assert result == "Multi-agent orchestration is powerful."
    mock_post.assert_called_once()

@patch("src.llm.llm_client.requests.post")
def test_generation_with_system_prompt(mock_post, client):
    mock_response = Mock()
    mock_response.json.return_value = {
        "response": "Specialized agents collaborate."
    }

    mock_post.return_value = mock_response

    client.generate(
        "Explain agent collaboration.",
        system_prompt="You are an AI architect.",
    )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["system"] == "You are an AI architect."

@patch("src.llm.llm_client.requests.post")
def test_empty_model_response(mock_post, client):
    mock_response = Mock()
    mock_response.json.return_value = {"response": ""}
    mock_post.return_value = mock_response

    with pytest.raises(RuntimeError):
        client.generate("Hello")

@patch("src.llm.llm_client.requests.post")
def test_connection_error(mock_post, client):
    import requests

    mock_post.side_effect = requests.exceptions.ConnectionError()

    with pytest.raises(RuntimeError, match="Could not connect"):
        client.generate("Hello")

@patch("src.llm.llm_client.requests.post")
def test_timeout_error(mock_post, client):
    import requests

    mock_post.side_effect = requests.exceptions.Timeout()

    with pytest.raises(RuntimeError, match="timed out"):
        client.generate("Hello")