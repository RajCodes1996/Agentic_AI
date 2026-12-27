
from unittest.mock import MagicMock, patch

import pytest

from src.agents.reviewer_agent import ReviewerAgent


APPROVED_RESPONSE = """
APPROVED: YES

FEEDBACK:
The report is well-structured, clear, and logically consistent.
It meets the review criteria.
"""


REJECTED_RESPONSE = """
APPROVED: NO

FEEDBACK:
The report needs a stronger introduction and more detailed
analysis. Some conclusions require better supporting evidence.
"""


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_approves_quality_report(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = APPROVED_RESPONSE
    mock_llm.return_value = mock_client

    agent = ReviewerAgent(provider="groq")

    result = agent.review("# Research Report\n\nAI is useful.")

    assert isinstance(result, dict)
    assert result["review_approved"] is True
    assert "well-structured" in result["review_feedback"]

    mock_client.generate.assert_called_once()


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_rejects_report_needing_revision(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = REJECTED_RESPONSE
    mock_llm.return_value = mock_client

    agent = ReviewerAgent(provider="groq")

    result = agent.review("# Incomplete Research Report")

    assert result["review_approved"] is False
    assert "stronger introduction" in result["review_feedback"]


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_rejects_empty_report(mock_llm):

    agent = ReviewerAgent(provider="groq")

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.review("")


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_rejects_whitespace_report(mock_llm):

    agent = ReviewerAgent(provider="groq")

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.review("   ")


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_rejects_none_report(mock_llm):

    agent = ReviewerAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.review(None)


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_rejects_empty_llm_response(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = ""
    mock_llm.return_value = mock_client

    agent = ReviewerAgent(provider="groq")

    with pytest.raises(ValueError, match="empty response"):
        agent.review("# Research Report")


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_rejects_invalid_response_format(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = (
        "This report looks good."
    )
    mock_llm.return_value = mock_client

    agent = ReviewerAgent(provider="groq")

    with pytest.raises(ValueError, match="invalid response format"):
        agent.review("# Research Report")


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_rejects_empty_feedback(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = """
APPROVED: YES

FEEDBACK:
"""
    mock_llm.return_value = mock_client

    agent = ReviewerAgent(provider="groq")

    with pytest.raises(ValueError, match="feedback cannot be empty"):
        agent.review("# Research Report")


@patch("src.agents.reviewer_agent.LLMClient")
def test_reviewer_propagates_llm_error(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.side_effect = RuntimeError(
        "LLM service unavailable"
    )
    mock_llm.return_value = mock_client

    agent = ReviewerAgent(provider="groq")

    with pytest.raises(RuntimeError, match="LLM service unavailable"):
        agent.review("# Research Report")
