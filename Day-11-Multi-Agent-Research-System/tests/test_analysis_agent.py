
import pytest

from src.agents.analysis_agent import AnalysisAgent


def test_analysis_generates_analysis_and_insights():

    agent = AnalysisAgent()

    findings = [
        """
        TASK 1:
        AI improves operational efficiency.
        Machine learning supports data-driven decisions.

        TASK 2:
        Healthcare is an important AI application area.
        AI helps healthcare professionals analyze medical data.
        """
    ]

    result = agent.analyze(findings)

    assert isinstance(result, dict)
    assert "analysis" in result
    assert "key_insights" in result

    assert result["analysis"]
    assert len(result["key_insights"]) == 3

    assert "AI improves operational efficiency" in result["analysis"]


def test_analysis_rejects_empty_findings():

    agent = AnalysisAgent()

    with pytest.raises(ValueError, match="non-empty list"):
        agent.analyze([])


def test_analysis_rejects_none_findings():

    agent = AnalysisAgent()

    with pytest.raises(ValueError):
        agent.analyze(None)


def test_analysis_rejects_non_list_findings():

    agent = AnalysisAgent()

    with pytest.raises(ValueError):
        agent.analyze("Some research findings")


def test_analysis_rejects_empty_finding():

    agent = AnalysisAgent()

    with pytest.raises(ValueError, match="empty values"):
        agent.analyze(["Valid finding", ""])


def test_analysis_rejects_unusable_findings():

    agent = AnalysisAgent()

    with pytest.raises(ValueError, match="analyzable content"):
        agent.analyze(["TASK 1:", "TASK 2:"])


def test_analysis_removes_duplicate_statements():

    agent = AnalysisAgent()

    findings = [
        "AI improves efficiency. AI improves efficiency. "
        "Machine learning supports predictions."
    ]

    result = agent.analyze(findings)

    assert result["key_insights"].count(
        "AI improves efficiency."
    ) == 1
