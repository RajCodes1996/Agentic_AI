
import pytest
import requests
from unittest.mock import Mock, patch

from src.llm.ollama_client import OllamaClient, OllamaError


@pytest.fixture
def client():
    return OllamaClient(
        base_url="http://localhost:11434",
        model="llama3.2:3b",
        timeout=30,
    )


def mock_response(content="Test response"):
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {
        "message": {
            "content": content
        }
    }
    return response


def test_successful_generation(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        mock_post.return_value = mock_response(
            "Your tasks are ready."
        )

        result = client.generate("Plan my day")

    assert result == "Your tasks are ready."
    mock_post.assert_called_once()


def test_generation_sends_correct_payload(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        mock_post.return_value = mock_response()

        client.generate(
            prompt="Plan my day",
            system_prompt="You are a productivity assistant.",
            temperature=0.7,
            max_tokens=500,
        )

    kwargs = mock_post.call_args.kwargs
    payload = kwargs["json"]

    assert payload["model"] == "llama3.2:3b"
    assert payload["stream"] is False
    assert payload["messages"][0] == {
        "role": "system",
        "content": "You are a productivity assistant.",
    }
    assert payload["messages"][1] == {
        "role": "user",
        "content": "Plan my day",
    }
    assert payload["options"]["temperature"] == 0.7
    assert payload["options"]["num_predict"] == 500


def test_generation_without_system_prompt(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        mock_post.return_value = mock_response()

        client.generate("Plan my day")

    payload = mock_post.call_args.kwargs["json"]

    assert len(payload["messages"]) == 1
    assert payload["messages"][0]["role"] == "user"


def test_request_connection_failure(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        mock_post.side_effect = requests.exceptions.ConnectionError(
            "Server unavailable"
        )

        with pytest.raises(OllamaError, match="Ollama request failed"):
            client.generate("Plan my day")


def test_http_error(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        response = Mock()
        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError("HTTP 500")
        )
        mock_post.return_value = response

        with pytest.raises(OllamaError, match="Ollama request failed"):
            client.generate("Plan my day")


def test_invalid_json_response(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.side_effect = ValueError("Invalid JSON")
        mock_post.return_value = response

        with pytest.raises(OllamaError, match="Invalid Ollama response"):
            client.generate("Plan my day")


def test_empty_response(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        mock_post.return_value = mock_response("   ")

        with pytest.raises(OllamaError, match="empty or invalid"):
            client.generate("Plan my day")


def test_invalid_prompt(client):
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        client.generate("   ")


def test_invalid_temperature(client):
    with pytest.raises(ValueError, match="Temperature"):
        client.generate("Plan my day", temperature=3.0)


def test_invalid_max_tokens(client):
    with pytest.raises(ValueError, match="Maximum tokens"):
        client.generate("Plan my day", max_tokens=0)


def test_request_uses_configured_timeout(client):
    with patch(
        "src.llm.ollama_client.requests.post"
    ) as mock_post:
        mock_post.return_value = mock_response()

        client.generate("Plan my day")

    assert mock_post.call_args.kwargs["timeout"] == 30


def test_base_url_trailing_slash_removed():
    client = OllamaClient(
        base_url="http://localhost:11434/",
        model="llama3.2:3b",
    )

    assert client.base_url == "http://localhost:11434"
