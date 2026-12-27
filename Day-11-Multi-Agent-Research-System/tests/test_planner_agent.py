
import pytest
from unittest.mock import MagicMock, patch

from src.agents.planner_agent import PlannerAgent


def test_planner_generates_tasks():

    with patch(
        "src.agents.planner_agent.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()

        mock_client.generate.return_value = """
1. Research AI fundamentals.
2. Identify healthcare applications.
3. Analyze current developments.
4. Investigate challenges.
5. Explore future opportunities.
"""

        mock_llm.return_value = mock_client

        planner = PlannerAgent(provider="groq")

        result = planner.plan("AI in Healthcare")

        assert len(result) == 5
        assert result[0] == "Research AI fundamentals."
        assert result[1] == "Identify healthcare applications."


def test_planner_rejects_empty_topic():

    planner = PlannerAgent.__new__(PlannerAgent)

    with pytest.raises(
        ValueError,
        match="Research topic cannot be empty"
    ):
        planner.plan("")


def test_planner_rejects_whitespace_topic():

    planner = PlannerAgent.__new__(PlannerAgent)

    with pytest.raises(
        ValueError,
        match="Research topic cannot be empty"
    ):
        planner.plan("   ")


def test_planner_rejects_empty_llm_response():

    with patch(
        "src.agents.planner_agent.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()
        mock_client.generate.return_value = ""
        mock_llm.return_value = mock_client

        planner = PlannerAgent(provider="groq")

        with pytest.raises(
            ValueError,
            match="Planner returned an empty response"
        ):
            planner.plan("Artificial Intelligence")


def test_planner_removes_bullet_formatting():

    with patch(
        "src.agents.planner_agent.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()

        mock_client.generate.return_value = """
- Research AI applications.
- Analyze AI limitations.
* Explore future developments.
"""

        mock_llm.return_value = mock_client

        planner = PlannerAgent(provider="ollama")

        result = planner.plan("Artificial Intelligence")

        assert result == [
            "Research AI applications.",
            "Analyze AI limitations.",
            "Explore future developments."
        ]


def test_planner_rejects_unstructured_empty_tasks():

    with patch(
        "src.agents.planner_agent.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()
        mock_client.generate.return_value = "   "
        mock_llm.return_value = mock_client

        planner = PlannerAgent(provider="groq")

        with pytest.raises(
            ValueError,
            match="Planner returned an empty response"
        ):
            planner.plan("Machine Learning")
