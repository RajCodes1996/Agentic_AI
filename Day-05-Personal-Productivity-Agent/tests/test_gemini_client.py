
import pytest
from unittest.mock import Mock, patch

from src.llm.gemini_client import GeminiClient, GeminiError


@pytest.fixture
def client():
    with patch("src.llm.gemini_client.genai.Client"):
        return GeminiClient(
            api_key="fake-api-key",
            model="gemini-2.5-flash",
            timeout=30,
        )


def mock_response(content="Gemini test response"):
    response = Mock()
    response.text = content
    return response


def test_successful_generation(client):
    client.client.models.generate_content.return_value = (
        mock_response("Your tasks are ready.")
    )

    result = client.generate("Plan my day")

    assert result == "Your tasks are ready."
    client.client.models.generate_content.assert_called_once()


def test_generation_sends_correct_parameters(client):
    client.client.models.generate_content.return_value = (
        mock_response()
    )

    client.generate(
        prompt="Plan my day",
        system_prompt="You are a productivity assistant.",
        temperature=0.7,
        max_tokens=500,
    )

    kwargs = client.client.models.generate_content.call_args.kwargs

    assert kwargs["model"] == "gemini-2.5-flash"
    assert kwargs["contents"] == "Plan my day"

    config = kwargs["config"]

    assert config.system_instruction == (
        "You are a productivity assistant."
    )
    assert config.temperature == 0.7
    assert config.max_output_tokens == 500


def test_generation_without_system_prompt(client):
    client.client.models.generate_content.return_value = (
        mock_response()
    )

    client.generate("Plan my day")

    kwargs = client.client.models.generate_content.call_args.kwargs

    assert kwargs["config"].system_instruction is None


def test_api_failure(client):
    client.client.models.generate_content.side_effect = (
        RuntimeError("Gemini API unavailable")
    )

    with pytest.raises(GeminiError, match="Gemini request failed"):
        client.generate("Plan my day")


def test_empty_response(client):
    client.client.models.generate_content.return_value = (
        mock_response("   ")
    )

    with pytest.raises(GeminiError, match="empty or invalid"):
        client.generate("Plan my day")


def test_none_response_text(client):
    client.client.models.generate_content.return_value = (
        mock_response(None)
    )

    with pytest.raises(GeminiError, match="empty or invalid"):
        client.generate("Plan my day")


def test_invalid_prompt(client):
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        client.generate("   ")

    client.client.models.generate_content.assert_not_called()


def test_invalid_temperature(client):
    with pytest.raises(ValueError, match="Temperature"):
        client.generate(
            "Plan my day",
            temperature=3.0,
        )

    client.client.models.generate_content.assert_not_called()


def test_invalid_max_tokens(client):
    with pytest.raises(ValueError, match="Maximum tokens"):
        client.generate(
            "Plan my day",
            max_tokens=0,
        )

    client.client.models.generate_content.assert_not_called()


def test_missing_api_key():
    with pytest.raises(ValueError, match="API key is required"):
        GeminiClient(
            api_key="",
            model="gemini-2.5-flash",
        )


def test_missing_model():
    with pytest.raises(ValueError, match="model is required"):
        GeminiClient(
            api_key="fake-api-key",
            model="",
        )


def test_sdk_initialization_failure():
    with patch(
        "src.llm.gemini_client.genai.Client",
        side_effect=RuntimeError("Initialization failed"),
    ):
        with pytest.raises(
            GeminiError,
            match="Failed to initialize Gemini client",
        ):
            GeminiClient(
                api_key="fake-api-key",
                model="gemini-2.5-flash",
            )


def test_timeout_is_converted_to_milliseconds():
    with patch(
        "src.llm.gemini_client.genai.Client"
    ) as mock_client:
        GeminiClient(
            api_key="fake-api-key",
            model="gemini-2.5-flash",
            timeout=30,
        )

    kwargs = mock_client.call_args.kwargs

    assert kwargs["http_options"].timeout == 30000
