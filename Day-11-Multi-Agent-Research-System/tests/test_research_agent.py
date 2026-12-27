
from unittest.mock import MagicMock, patch

import pytest

from src.agents.research_agent import ResearchAgent


@patch("src.agents.research_agent.LLMClient")
def test_research_processes_multiple_tasks(mock_llm):
    mock_client = MagicMock()
    mock_client.generate.side_effect = [
        "Machine learning enables computers to learn from data.",
        "AI is used in healthcare, finance, and education."
    ]
    mock_llm.return_value = mock_client

    agent = ResearchAgent(provider="groq")

    plan = [
        "Research machine learning fundamentals.",
        "Explore AI applications."
    ]

    findings = agent.research(plan)

    assert len(findings) == 2
    assert "machine learning" in findings[0].lower()
    assert "healthcare" in findings[1].lower()
    assert mock_client.generate.call_count == 2


@patch("src.agents.research_agent.LLMClient")
def test_research_rejects_empty_plan(mock_llm):
    agent = ResearchAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.research([])


@patch("src.agents.research_agent.LLMClient")
def test_research_rejects_none_plan(mock_llm):
    agent = ResearchAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.research(None)


@patch("src.agents.research_agent.LLMClient")
def test_research_rejects_non_list_plan(mock_llm):
    agent = ResearchAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.research("Research artificial intelligence")


@patch("src.agents.research_agent.LLMClient")
def test_research_rejects_empty_task(mock_llm):
    agent = ResearchAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.research(["Research AI", ""])


@patch("src.agents.research_agent.LLMClient")
def test_research_rejects_whitespace_task(mock_llm):
    agent = ResearchAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.research(["   "])


@patch("src.agents.research_agent.LLMClient")
def test_research_rejects_empty_llm_response(mock_llm):
    mock_client = MagicMock()
    mock_client.generate.return_value = ""
    mock_llm.return_value = mock_client

    agent = ResearchAgent(provider="groq")

    with pytest.raises(ValueError, match="empty"):
        agent.research(["Research AI"])



@patch("src.agents.research_agent.LLMClient")
def test_research_processes_multiple_tasks(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = """
TASK 1:
Machine learning enables computers to learn from data.

TASK 2:
AI is used in healthcare, finance, and education.
"""
    mock_llm.return_value = mock_client

    agent = ResearchAgent(provider="groq")

    plan = [
        "Research machine learning fundamentals.",
        "Explore AI applications."
    ]

    findings = agent.research(plan)

    assert isinstance(findings, list)
    assert len(findings) == 1

    assert "Machine learning" in findings[0]
    assert "healthcare" in findings[0]

    mock_client.generate.assert_called_once()