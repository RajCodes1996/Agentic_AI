
import pytest
import requests

from unittest.mock import Mock, patch

from src.llm.llm_client import LLMClient


def test_client_initialization():
    client = LLMClient()

    assert client.model == "qwen2.5:0.5b"
    assert client.timeout == 180


def test_custom_initialization():
    client = LLMClient(
        model="custom-model",
        base_url="http://localhost:11434/",
        timeout=60,
    )

    assert client.model == "custom-model"
    assert client.base_url == "http://localhost:11434"
    assert client.timeout == 60


def test_invalid_model():
    with pytest.raises(ValueError):
        LLMClient(model="")


def test_invalid_timeout():
    with pytest.raises(ValueError):
        LLMClient(timeout=0)


def test_empty_prompt():
    client = LLMClient()

    with pytest.raises(ValueError):
        client.generate("")


def test_invalid_temperature():
    client = LLMClient()

    with pytest.raises(ValueError):
        client.generate("Hello", temperature=3)


def test_invalid_max_tokens():
    client = LLMClient()

    with pytest.raises(ValueError):
        client.generate("Hello", max_tokens=0)


@patch("src.llm.llm_client.requests.post")
def test_successful_generation(mock_post):
    mock_response = Mock()

    mock_response.json.return_value = {
        "response": "Hello from Ollama!"
    }

    mock_post.return_value = mock_response

    client = LLMClient()

    result = client.generate("Say hello")

    assert result == "Hello from Ollama!"

    mock_post.assert_called_once()


@patch("src.llm.llm_client.requests.post")
def test_generation_with_system_prompt(mock_post):
    mock_response = Mock()

    mock_response.json.return_value = {
        "response": "Task completed."
    }

    mock_post.return_value = mock_response

    client = LLMClient()

    result = client.generate(
        "Complete the task.",
        system_prompt="You are an execution agent.",
    )

    assert result == "Task completed."

    payload = mock_post.call_args.kwargs["json"]

    assert payload["system"] == "You are an execution agent."


@patch("src.llm.llm_client.requests.post")
def test_empty_model_response(mock_post):
    mock_response = Mock()

    mock_response.json.return_value = {
        "response": ""
    }

    mock_post.return_value = mock_response

    client = LLMClient()

    with pytest.raises(RuntimeError, match="empty response"):
        client.generate("Hello")


@patch("src.llm.llm_client.requests.post")
def test_connection_error(mock_post):
    mock_post.side_effect = requests.exceptions.ConnectionError()

    client = LLMClient()

    with pytest.raises(RuntimeError, match="Could not connect"):
        client.generate("Hello")


@patch("src.llm.llm_client.requests.post")
def test_timeout_error(mock_post):
    mock_post.side_effect = requests.exceptions.Timeout()

    client = LLMClient()

    with pytest.raises(RuntimeError, match="timed out"):
        client.generate("Hello")
