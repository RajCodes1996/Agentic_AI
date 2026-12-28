
import pytest

from src.agents.reviewer_agent import ReviewerAgent


VALID_REPORT = """
# Research Report: Artificial Intelligence

## Executive Summary
Artificial intelligence is transforming many industries.

## Introduction
Artificial intelligence enables machines to perform intelligent tasks.

## Research Findings
AI applications include healthcare, education, and transportation.

## Detailed Analysis
AI improves efficiency while introducing technical and ethical challenges.

## Key Insights
Responsible AI development requires transparency and human oversight.

## Limitations and Research Gaps
Current AI systems still face reliability and data quality limitations.

## Conclusion
AI offers significant opportunities when developed responsibly.
"""


def test_reviewer_approves_complete_report():

    agent = ReviewerAgent()

    result = agent.review(VALID_REPORT)

    assert isinstance(result, dict)
    assert result["review_approved"] is True
    assert "Structural review passed" in result["review_feedback"]


def test_reviewer_rejects_missing_sections():

    agent = ReviewerAgent()

    report = """
# Research Report

## Introduction
This report examines artificial intelligence applications.
"""

    result = agent.review(report)

    assert result["review_approved"] is False
    assert "Missing required sections" in result["review_feedback"]


def test_reviewer_rejects_empty_section():

    agent = ReviewerAgent()

    report = VALID_REPORT.replace(
        "## Introduction\nArtificial intelligence enables machines to perform intelligent tasks.",
        "## Introduction\n"
    )

    result = agent.review(report)

    assert result["review_approved"] is False
    assert "contain no content" in result["review_feedback"]


def test_reviewer_rejects_placeholder_text():

    agent = ReviewerAgent()

    report = VALID_REPORT.replace(
        "AI applications include healthcare, education, and transportation.",
        "TODO: Add research findings here."
    )

    result = agent.review(report)

    assert result["review_approved"] is False
    assert "placeholder" in result["review_feedback"].lower()


def test_reviewer_rejects_insufficient_section_content():

    agent = ReviewerAgent()

    report = VALID_REPORT.replace(
        "AI applications include healthcare, education, and transportation.",
        "AI is useful."
    )

    result = agent.review(report)

    assert result["review_approved"] is False
    assert "insufficient content" in result["review_feedback"]


def test_reviewer_rejects_empty_report():

    agent = ReviewerAgent()

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.review("")


def test_reviewer_rejects_whitespace_report():

    agent = ReviewerAgent()

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.review("   ")


def test_reviewer_rejects_none_report():

    agent = ReviewerAgent()

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.review(None)


def test_reviewer_does_not_require_llm():

    agent = ReviewerAgent(provider="ollama")

    assert agent.provider == "python"

    result = agent.review(VALID_REPORT)

    assert result["review_approved"] is True
