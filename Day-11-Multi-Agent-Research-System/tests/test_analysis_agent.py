
from unittest.mock import MagicMock, patch

import pytest

from src.agents.analysis_agent import AnalysisAgent


VALID_RESPONSE = """
ANALYSIS:
The findings indicate that AI adoption is increasing across
multiple industries. Machine learning is a major contributor
to this development.

KEY INSIGHTS:
1. AI improves operational efficiency.
2. Machine learning supports data-driven decisions.
3. Healthcare is an important AI application area.
"""


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_generates_analysis_and_insights(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = VALID_RESPONSE
    mock_llm.return_value = mock_client

    agent = AnalysisAgent(provider="groq")

    findings = [
        "AI is being adopted in healthcare.",
        "Machine learning improves predictions."
    ]

    result = agent.analyze(findings)

    assert isinstance(result, dict)
    assert "analysis" in result
    assert "key_insights" in result

    assert "AI adoption" in result["analysis"]
    assert len(result["key_insights"]) == 3

    mock_client.generate.assert_called_once()


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_rejects_empty_findings(mock_llm):

    agent = AnalysisAgent(provider="groq")

    with pytest.raises(ValueError, match="non-empty list"):
        agent.analyze([])


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_rejects_none_findings(mock_llm):

    agent = AnalysisAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.analyze(None)


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_rejects_non_list_findings(mock_llm):

    agent = AnalysisAgent(provider="groq")

    with pytest.raises(ValueError):
        agent.analyze("Some research findings")


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_rejects_empty_finding(mock_llm):

    agent = AnalysisAgent(provider="groq")

    with pytest.raises(ValueError, match="empty values"):
        agent.analyze(["Valid finding", ""])


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_rejects_empty_llm_response(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = ""
    mock_llm.return_value = mock_client

    agent = AnalysisAgent(provider="groq")

    with pytest.raises(ValueError, match="empty response"):
        agent.analyze(["AI research finding"])


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_rejects_invalid_response_format(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.return_value = (
        "This response does not contain the required sections."
    )
    mock_llm.return_value = mock_client

    agent = AnalysisAgent(provider="groq")

    with pytest.raises(ValueError, match="invalid response format"):
        agent.analyze(["AI research finding"])


@patch("src.agents.analysis_agent.LLMClient")
def test_analysis_propagates_llm_error(mock_llm):

    mock_client = MagicMock()
    mock_client.generate.side_effect = RuntimeError(
        "LLM service unavailable"
    )
    mock_llm.return_value = mock_client

    agent = AnalysisAgent(provider="groq")

    with pytest.raises(RuntimeError, match="LLM service unavailable"):
        agent.analyze(["AI research finding"])
