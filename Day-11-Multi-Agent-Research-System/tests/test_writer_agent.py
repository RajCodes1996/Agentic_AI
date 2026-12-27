
from unittest.mock import MagicMock, patch

import pytest

from src.agents.writer_agent import WriterAgent


VALID_REPORT = """
# Research Report: Artificial Intelligence

## Executive Summary
AI is transforming multiple industries.

## Introduction
Artificial Intelligence is an important technology.

## Research Findings
AI is increasingly used in healthcare.

## Detailed Analysis
Machine learning supports predictive analysis.

## Key Insights
- AI improves operational efficiency.
- AI supports data-driven decisions.

## Limitations and Research Gaps
Further research is needed.

## Conclusion
AI has significant potential.
"""


@pytest.fixture
def valid_inputs():
    return {
        "topic": "Artificial Intelligence",
        "research_findings": [
            "AI is increasingly used in healthcare.",
            "Machine learning improves predictions."
        ],
        "analysis": "AI supports better data-driven decisions.",
        "key_insights": [
            "AI improves operational efficiency.",
            "Machine learning supports predictions."
        ]
    }


@patch("src.agents.writer_agent.LLMClient")
def test_writer_generates_report(mock_llm, valid_inputs):

    mock_client = MagicMock()
    mock_client.generate.return_value = VALID_REPORT
    mock_llm.return_value = mock_client

    agent = WriterAgent(provider="groq")

    result = agent.write(**valid_inputs)

    assert isinstance(result, str)
    assert "# Research Report" in result
    assert "Executive Summary" in result
    assert "Conclusion" in result

    mock_client.generate.assert_called_once()


@patch("src.agents.writer_agent.LLMClient")
def test_writer_rejects_empty_topic(mock_llm, valid_inputs):

    agent = WriterAgent(provider="groq")

    valid_inputs["topic"] = ""

    with pytest.raises(ValueError, match="topic"):
        agent.write(**valid_inputs)


@patch("src.agents.writer_agent.LLMClient")
def test_writer_rejects_empty_research_findings(mock_llm, valid_inputs):

    agent = WriterAgent(provider="groq")

    valid_inputs["research_findings"] = []

    with pytest.raises(ValueError, match="Research findings"):
      agent.write(**valid_inputs)


@patch("src.agents.writer_agent.LLMClient")
def test_writer_rejects_empty_finding(mock_llm, valid_inputs):

    agent = WriterAgent(provider="groq")

    valid_inputs["research_findings"] = [""]

    with pytest.raises(ValueError, match="empty values"):
        agent.write(**valid_inputs)


@patch("src.agents.writer_agent.LLMClient")
def test_writer_rejects_empty_analysis(mock_llm, valid_inputs):

    agent = WriterAgent(provider="groq")

    valid_inputs["analysis"] = ""

    with pytest.raises(ValueError, match="Analysis"):
        agent.write(**valid_inputs)


@patch("src.agents.writer_agent.LLMClient")
def test_writer_rejects_empty_key_insights(mock_llm, valid_inputs):

    agent = WriterAgent(provider="groq")

    valid_inputs["key_insights"] = []

    with pytest.raises(ValueError, match="Key insights"):
        agent.write(**valid_inputs)


@patch("src.agents.writer_agent.LLMClient")
def test_writer_rejects_empty_llm_response(mock_llm, valid_inputs):

    mock_client = MagicMock()
    mock_client.generate.return_value = ""
    mock_llm.return_value = mock_client

    agent = WriterAgent(provider="groq")

    with pytest.raises(ValueError, match="empty response"):
        agent.write(**valid_inputs)


@patch("src.agents.writer_agent.LLMClient")
def test_writer_propagates_llm_error(mock_llm, valid_inputs):

    mock_client = MagicMock()
    mock_client.generate.side_effect = RuntimeError(
        "LLM service unavailable"
    )
    mock_llm.return_value = mock_client

    agent = WriterAgent(provider="groq")

    with pytest.raises(RuntimeError, match="LLM service unavailable"):
        agent.write(**valid_inputs)
