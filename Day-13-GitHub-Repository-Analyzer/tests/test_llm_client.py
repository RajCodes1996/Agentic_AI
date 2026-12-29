
import pytest
import requests
from unittest.mock import Mock

from src.llm.llm_client import LLMClient


def test_generates_response():
    session = Mock()
    response = Mock()
    response.json.return_value = {
        "response": "This code defines a calculator."
    }
    session.post.return_value = response

    client = LLMClient(session=session)

    result = client.generate("Explain this code")

    assert result == "This code defines a calculator."
    session.post.assert_called_once()


def test_sends_expected_payload():
    session = Mock()
    response = Mock()
    response.json.return_value = {"response": "Analysis"}
    session.post.return_value = response

    client = LLMClient(
        model="qwen2.5:0.5b",
        session=session
    )

    client.generate(
        "Explain this code",
        system_prompt="You are a code reviewer.",
        max_tokens=300,
        temperature=0.2
    )

    payload = session.post.call_args.kwargs["json"]

    assert payload["model"] == "qwen2.5:0.5b"
    assert payload["stream"] is False
    assert payload["system"] == "You are a code reviewer."
    assert payload["options"]["num_predict"] == 300


def test_rejects_empty_prompt():
    client = LLMClient(session=Mock())

    with pytest.raises(ValueError):
        client.generate("  ")


def test_rejects_invalid_max_tokens():
    client = LLMClient(session=Mock())

    with pytest.raises(ValueError):
        client.generate("Explain code", max_tokens=0)


def test_rejects_invalid_temperature():
    client = LLMClient(session=Mock())

    with pytest.raises(ValueError):
        client.generate("Explain code", temperature=3)


def test_handles_request_failure():
    session = Mock()
    session.post.side_effect = requests.RequestException(
        "Connection failed"
    )

    client = LLMClient(session=session)

    with pytest.raises(RuntimeError, match="Ollama request failed"):
        client.generate("Explain code")


def test_handles_empty_response():
    session = Mock()
    response = Mock()
    response.json.return_value = {"response": "  "}
    session.post.return_value = response

    client = LLMClient(session=session)

    with pytest.raises(RuntimeError, match="empty analysis"):
        client.generate("Explain code")
