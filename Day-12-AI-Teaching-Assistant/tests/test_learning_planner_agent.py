
from unittest.mock import patch

import pytest

from src.agents.learning_planner_agent import LearningPlannerAgent


@patch("src.agents.learning_planner_agent.LLMClient")
def test_learning_planner_creates_plan(mock_client):

    mock_client.return_value.generate.return_value = (
        "MODULE 1: Introduction\n"
        "Learning Objective: Understand the basics.\n"
        "Practical Activity: Explore examples."
    )

    agent = LearningPlannerAgent()

    result = agent.create_plan("Machine Learning")

    assert isinstance(result, str)
    assert "MODULE 1" in result


@pytest.mark.parametrize(
    "level",
    ["beginner", "intermediate", "advanced"]
)
@patch("src.agents.learning_planner_agent.LLMClient")
def test_learning_planner_supports_all_levels(mock_client, level):

    mock_client.return_value.generate.return_value = "Learning roadmap."

    agent = LearningPlannerAgent()

    result = agent.create_plan(
        "Python Programming",
        level=level
    )

    assert result == "Learning roadmap."


@pytest.mark.parametrize(
    "topic",
    ["", "   ", None]
)
def test_learning_planner_rejects_empty_topic(topic):

    agent = LearningPlannerAgent()

    with pytest.raises(ValueError):
        agent.create_plan(topic)


def test_learning_planner_rejects_invalid_level():

    agent = LearningPlannerAgent()

    with pytest.raises(ValueError):
        agent.create_plan(
            "Python",
            level="expert"
        )


def test_learning_planner_rejects_non_string_level():

    agent = LearningPlannerAgent()

    with pytest.raises(ValueError):
        agent.create_plan(
            "Python",
            level=None
        )


@patch("src.agents.learning_planner_agent.LLMClient")
def test_learning_planner_rejects_empty_response(mock_client):

    mock_client.return_value.generate.return_value = " "

    agent = LearningPlannerAgent()

    with pytest.raises(ValueError):
        agent.create_plan("Python")
