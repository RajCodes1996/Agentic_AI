
from unittest.mock import Mock, patch

import pytest

from src.agents.tutor_agent import TutorAgent


@patch("src.agents.tutor_agent.LLMClient")
def test_tutor_generates_explanation(mock_client):

    mock_instance = mock_client.return_value

    mock_instance.generate.return_value = (
        "Machine learning enables computers to learn from data."
    )

    agent = TutorAgent()

    result = agent.explain(
        "What is Machine Learning?",
        level="beginner"
    )

    assert isinstance(result, str)
    assert "Machine learning" in result
    mock_instance.generate.assert_called_once()


@pytest.mark.parametrize(
    "level",
    ["beginner", "intermediate", "advanced"]
)
@patch("src.agents.tutor_agent.LLMClient")
def test_tutor_supports_all_levels(mock_client, level):

    mock_client.return_value.generate.return_value = (
        "A concept explanation."
    )

    agent = TutorAgent()

    result = agent.explain(
        "Explain neural networks",
        level=level
    )

    assert result == "A concept explanation."


@pytest.mark.parametrize(
    "question",
    ["", "   ", None]
)
def test_tutor_rejects_empty_question(question):

    agent = TutorAgent()

    with pytest.raises(ValueError):
        agent.explain(question)


def test_tutor_rejects_invalid_level():

    agent = TutorAgent()

    with pytest.raises(ValueError):
        agent.explain(
            "Explain Python",
            level="expert"
        )


def test_tutor_rejects_non_string_level():

    agent = TutorAgent()

    with pytest.raises(ValueError):
        agent.explain(
            "Explain Python",
            level=None
        )


@patch("src.agents.tutor_agent.LLMClient")
def test_tutor_rejects_empty_llm_response(mock_client):

    mock_client.return_value.generate.return_value = "   "

    agent = TutorAgent()

    with pytest.raises(ValueError):
        agent.explain("Explain Python")
