
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from config import settings
from src.llm.llm_client import LLMClient, LLMUnavailableError


# ==========================================
# TEST HELPERS
# ==========================================

def make_groq_client(content="Groq test response"):
    client = MagicMock()

    client.chat.completions.create.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=content)
            )
        ]
    )

    return client


def make_ollama_session(content="Ollama test response"):
    session = MagicMock()

    response = MagicMock()
    response.json.return_value = {
        "message": {
            "content": content
        }
    }

    session.post.return_value = response

    return session


# ==========================================
# INITIALIZATION TESTS
# ==========================================

def test_default_providers(monkeypatch):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "groq")
    monkeypatch.setattr(
        settings, "LLM_FALLBACK_PROVIDER", "ollama"
    )

    client = LLMClient()

    assert client.provider == "groq"
    assert client.fallback_provider == "ollama"


def test_invalid_primary_provider():
    with pytest.raises(ValueError):
        LLMClient(provider="gemini")


def test_invalid_fallback_provider():
    with pytest.raises(ValueError):
        LLMClient(
            provider="groq",
            fallback_provider="gemini",
        )


def test_same_primary_and_fallback_provider():
    with pytest.raises(ValueError):
        LLMClient(
            provider="groq",
            fallback_provider="groq",
        )


# ==========================================
# GROQ TESTS
# ==========================================

def test_groq_generation():
    groq = make_groq_client()

    client = LLMClient(
        provider="groq",
        fallback_provider="ollama",
        groq_client=groq,
    )

    result = client.generate("Analyze this dataset.")

    assert result == "Groq test response"
    assert client.last_provider == "groq"
    assert client.last_attempts == ["groq"]


def test_groq_receives_system_prompt():
    groq = make_groq_client()

    client = LLMClient(
        provider="groq",
        groq_client=groq,
    )

    client.generate(
        "Analyze sales.",
        system_prompt="You are a data analyst.",
    )

    call_args = groq.chat.completions.create.call_args
    messages = call_args.kwargs["messages"]

    assert messages[0]["role"] == "system"
    assert messages[0]["content"] == "You are a data analyst."


def test_groq_missing_api_key_uses_fallback(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")

    session = make_ollama_session()

    client = LLMClient(
        provider="groq",
        fallback_provider="ollama",
        http_session=session,
    )

    result = client.generate("Analyze this dataset.")

    assert result == "Ollama test response"
    assert client.last_provider == "ollama"
    assert client.last_attempts == ["groq", "ollama"]


# ==========================================
# OLLAMA TESTS
# ==========================================

def test_ollama_generation():
    session = make_ollama_session()

    client = LLMClient(
        provider="ollama",
        fallback_provider="groq",
        http_session=session,
    )

    result = client.generate("Analyze this dataset.")

    assert result == "Ollama test response"
    assert client.last_provider == "ollama"


def test_ollama_receives_system_prompt():
    session = make_ollama_session()

    client = LLMClient(
        provider="ollama",
        http_session=session,
    )

    client.generate(
        "Analyze sales.",
        system_prompt="You are a data analyst.",
    )

    payload = session.post.call_args.kwargs["json"]

    assert payload["messages"][0]["role"] == "system"
    assert payload["messages"][0]["content"] == "You are a data analyst."


def test_ollama_failure_uses_groq():
    session = MagicMock()
    session.post.side_effect = RuntimeError("Ollama unavailable")

    groq = make_groq_client()

    client = LLMClient(
        provider="ollama",
        fallback_provider="groq",
        http_session=session,
        groq_client=groq,
    )

    result = client.generate("Analyze this dataset.")

    assert result == "Groq test response"
    assert client.last_provider == "groq"
    assert client.last_attempts == ["ollama", "groq"]


# ==========================================
# FALLBACK AND FAILURE TESTS
# ==========================================

def test_groq_failure_uses_ollama():
    groq = MagicMock()
    groq.chat.completions.create.side_effect = RuntimeError(
        "Groq unavailable"
    )

    session = make_ollama_session()

    client = LLMClient(
        provider="groq",
        fallback_provider="ollama",
        groq_client=groq,
        http_session=session,
    )

    result = client.generate("Analyze this dataset.")

    assert result == "Ollama test response"
    assert client.last_provider == "ollama"
    assert client.last_attempts == ["groq", "ollama"]


def test_both_providers_fail():
    groq = MagicMock()
    groq.chat.completions.create.side_effect = RuntimeError(
        "Groq unavailable"
    )

    session = MagicMock()
    session.post.side_effect = RuntimeError(
        "Ollama unavailable"
    )

    client = LLMClient(
        provider="groq",
        fallback_provider="ollama",
        groq_client=groq,
        http_session=session,
    )

    with pytest.raises(LLMUnavailableError):
        client.generate("Analyze this dataset.")

    assert client.last_provider is None
    assert client.last_attempts == ["groq", "ollama"]


def test_empty_groq_response_uses_ollama():
    groq = make_groq_client(content=None)
    session = make_ollama_session()

    client = LLMClient(
        provider="groq",
        fallback_provider="ollama",
        groq_client=groq,
        http_session=session,
    )

    result = client.generate("Analyze this dataset.")

    assert result == "Ollama test response"
    assert client.last_provider == "ollama"


# ==========================================
# INPUT VALIDATION TESTS
# ==========================================

def test_empty_prompt_rejected():
    client = LLMClient()

    with pytest.raises(ValueError):
        client.generate("   ")


def test_invalid_temperature_rejected():
    client = LLMClient()

    with pytest.raises(ValueError):
        client.generate("Analyze data.", temperature=3)


def test_invalid_max_tokens_rejected():
    client = LLMClient()

    with pytest.raises(ValueError):
        client.generate("Analyze data.", max_tokens=0)


def test_non_integer_max_tokens_rejected():
    client = LLMClient()

    with pytest.raises(ValueError):
        client.generate("Analyze data.", max_tokens=100.5)
