
import pytest
from unittest.mock import Mock

from config.settings import Settings
from src.llm.llm_client import LLMClient, LLMError


@pytest.fixture
def config():
    """Provide isolated test configuration."""

    return Settings(
        llm_provider="ollama",
        llm_fallback_provider="gemini",
        ollama_base_url="http://localhost:11434",
        ollama_model="llama3.2:3b",
        gemini_api_key="fake-api-key",
        gemini_model="gemini-2.5-flash",
        temperature=0.3,
        max_tokens=2048,
        request_timeout=60,
    )


@pytest.fixture
def ollama():
    return Mock()


@pytest.fixture
def gemini():
    return Mock()


@pytest.fixture
def llm_client(config, ollama, gemini):
    return LLMClient(
        config=config,
        ollama_client=ollama,
        gemini_client=gemini,
    )


def test_primary_provider_success(llm_client, ollama, gemini):
    ollama.generate.return_value = "Ollama response"

    result = llm_client.generate("Create a task list")

    assert result == "Ollama response"
    ollama.generate.assert_called_once()
    gemini.generate.assert_not_called()


def test_fallback_when_primary_fails(llm_client, ollama, gemini):
    ollama.generate.side_effect = RuntimeError("Ollama unavailable")
    gemini.generate.return_value = "Gemini response"

    result = llm_client.generate("Create a task list")

    assert result == "Gemini response"
    ollama.generate.assert_called_once()
    gemini.generate.assert_called_once()


def test_both_providers_fail(llm_client, ollama, gemini):
    ollama.generate.side_effect = RuntimeError("Ollama failed")
    gemini.generate.side_effect = RuntimeError("Gemini failed")

    with pytest.raises(LLMError, match="Both LLM providers failed"):
        llm_client.generate("Create a task list")


def test_primary_failure_without_fallback(config, ollama):
    config = Settings(
        llm_provider="ollama",
        llm_fallback_provider=None,
        ollama_base_url="http://localhost:11434",
        ollama_model="llama3.2:3b",
        gemini_api_key=None,
        gemini_model="gemini-2.5-flash",
        temperature=0.3,
        max_tokens=2048,
        request_timeout=60,
    )

    ollama.generate.side_effect = RuntimeError("Ollama failed")

    client = LLMClient(
        config=config,
        ollama_client=ollama,
    )

    with pytest.raises(LLMError, match="Primary provider"):
        client.generate("Create a task list")


def test_empty_prompt_rejected(llm_client, ollama, gemini):
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        llm_client.generate("   ")

    ollama.generate.assert_not_called()
    gemini.generate.assert_not_called()


def test_invalid_temperature_rejected(llm_client, ollama):
    with pytest.raises(ValueError, match="Temperature"):
        llm_client.generate(
            "Create a task list",
            temperature=3.0,
        )

    ollama.generate.assert_not_called()


def test_invalid_max_tokens_rejected(llm_client, ollama):
    with pytest.raises(ValueError, match="Maximum tokens"):
        llm_client.generate(
            "Create a task list",
            max_tokens=0,
        )

    ollama.generate.assert_not_called()


def test_custom_generation_parameters_forwarded(
    llm_client,
    ollama,
):
    ollama.generate.return_value = "Generated response"

    result = llm_client.generate(
        prompt="Plan my day",
        system_prompt="You are a productivity assistant.",
        temperature=0.7,
        max_tokens=500,
    )

    assert result == "Generated response"

    ollama.generate.assert_called_once_with(
        prompt="Plan my day",
        system_prompt="You are a productivity assistant.",
        temperature=0.7,
        max_tokens=500,
    )


def test_default_generation_parameters_forwarded(
    llm_client,
    ollama,
):
    ollama.generate.return_value = "Generated response"

    llm_client.generate("Plan my day")

    ollama.generate.assert_called_once_with(
        prompt="Plan my day",
        system_prompt=None,
        temperature=0.3,
        max_tokens=2048,
    )
