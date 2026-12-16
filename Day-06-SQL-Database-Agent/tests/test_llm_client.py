
import pytest

from src.llm.llm_client import LLMClient
from config.settings import Settings


def test_rejects_unsupported_provider():
    with pytest.raises(ValueError):
        LLMClient(provider="unknown")


def test_rejects_empty_prompt():
    client = LLMClient(provider="ollama")

    with pytest.raises(ValueError):
        client.generate("   ")


def test_ollama_provider(monkeypatch):
    client = LLMClient(provider="ollama")

    monkeypatch.setattr(
        client,
        "_generate_with_ollama",
        lambda prompt, system_instruction="": "Ollama response",
    )

    result = client.generate("Show all employees")

    assert result == "Ollama response"


def test_gemini_provider(monkeypatch):
    client = LLMClient(provider="gemini")

    monkeypatch.setattr(
        client,
        "_generate_with_gemini",
        lambda prompt, system_instruction="": "Gemini response",
    )

    result = client.generate("Show all employees")

    assert result == "Gemini response"


def test_hybrid_falls_back_to_gemini(monkeypatch):
    client = LLMClient(provider="hybrid")

    monkeypatch.setattr(
        Settings,
        "GEMINI_API_KEY",
        "test-api-key",
    )

    def failed_ollama(prompt, system_instruction=""):
        raise ConnectionError("Ollama unavailable")

    monkeypatch.setattr(
        client,
        "_generate_with_ollama",
        failed_ollama,
    )

    monkeypatch.setattr(
        client,
        "_generate_with_gemini",
        lambda prompt, system_instruction="": "Gemini fallback",
    )

    result = client.generate("Show all employees")

    assert result == "Gemini fallback"


def test_hybrid_fails_if_both_providers_fail(monkeypatch):
    client = LLMClient(provider="hybrid")

    monkeypatch.setattr(
        Settings,
        "GEMINI_API_KEY",
        "test-api-key",
    )

    def failed_provider(prompt, system_instruction=""):
        raise ConnectionError("Provider unavailable")

    monkeypatch.setattr(
        client,
        "_generate_with_ollama",
        failed_provider,
    )

    monkeypatch.setattr(
        client,
        "_generate_with_gemini",
        failed_provider,
    )

    with pytest.raises(RuntimeError, match="Both Ollama and Gemini"):
        client.generate("Show all employees")
