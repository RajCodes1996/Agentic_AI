
import pytest

from config.settings import settings
from src.synthesis.llm_client import (
    LLMClient,
    LLMClientError,
    LLMProviderError,
)


# Fake Ollama client
class FakeOllamaClient:

    def __init__(self, response=None, should_fail=False):
        self.response = response or {"response": "Local AI response"}
        self.should_fail = should_fail

    def generate(self, model, prompt):

        if self.should_fail:
            raise RuntimeError("Ollama unavailable")

        return self.response


# Fake Gemini client
class FakeGeminiModels:

    def __init__(self, response=None, should_fail=False):
        self.response = (
            "Gemini AI response" if response is None else response
)
        self.should_fail = should_fail

    def generate_content(self, model, contents):

        if self.should_fail:
            raise RuntimeError("Gemini unavailable")

        class Response:
            text = self.response

        return Response()


class FakeGeminiClient:

    def __init__(self, response=None, should_fail=False):
        self.models = FakeGeminiModels(response, should_fail)


# Test 1: Ollama generates a response
def test_ollama_generation(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "ollama")

    client = LLMClient(
        ollama_client=FakeOllamaClient()
    )

    result = client.generate("Explain artificial intelligence.")

    assert result == "Local AI response"


# Test 2: Gemini generates a response
def test_gemini_generation(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-api-key")

    client = LLMClient(
        gemini_client=FakeGeminiClient()
    )

    result = client.generate("Explain machine learning.")

    assert result == "Gemini AI response"


# Test 3: Hybrid mode falls back to Gemini
def test_hybrid_fallback_to_gemini(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "hybrid")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-api-key")

    client = LLMClient(
        ollama_client=FakeOllamaClient(should_fail=True),
        gemini_client=FakeGeminiClient(),
    )

    result = client.generate("Explain deep learning.")

    assert result == "Gemini AI response"


# Test 4: Hybrid mode fails if Gemini is not configured
def test_hybrid_without_gemini_key(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "hybrid")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")

    client = LLMClient(
        ollama_client=FakeOllamaClient(should_fail=True)
    )

    with pytest.raises(LLMProviderError):
        client.generate("Explain neural networks.")


# Test 5: Unsupported provider
def test_unsupported_provider(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "unknown")

    client = LLMClient()

    with pytest.raises(LLMProviderError):
        client.generate("Test prompt")


# Test 6: Empty prompt
def test_empty_prompt():

    client = LLMClient()

    with pytest.raises(LLMClientError):
        client.generate("   ")


# Test 7: Ollama returns empty response
def test_ollama_empty_response(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "ollama")

    client = LLMClient(
        ollama_client=FakeOllamaClient(
            response={"response": ""}
        )
    )

    with pytest.raises(LLMProviderError):
        client.generate("Explain AI.")


# Test 8: Gemini returns empty response
def test_gemini_empty_response(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-api-key")

    client = LLMClient(
        gemini_client=FakeGeminiClient(response="")
    )

    with pytest.raises(LLMProviderError):
        client.generate("Explain AI.")


# Test 9: Both providers fail in hybrid mode
def test_hybrid_both_providers_fail(monkeypatch):

    monkeypatch.setattr(settings, "LLM_PROVIDER", "hybrid")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-api-key")

    client = LLMClient(
        ollama_client=FakeOllamaClient(should_fail=True),
        gemini_client=FakeGeminiClient(should_fail=True),
    )

    with pytest.raises(LLMProviderError, match="Both Ollama and Gemini failed"):
        client.generate("Explain AI.")
