
import pytest

from src.agents.writer_agent import WriterAgent


@pytest.fixture
def valid_inputs():

    return {
        "topic": "Artificial Intelligence",
        "research_findings": [
            """
            TASK 1:
            AI is increasingly used in healthcare.
            Machine learning improves predictions.
            AI adoption faces data privacy challenges.
            """
        ],
        "analysis": (
            "AI supports data-driven decisions. "
            "Machine learning improves predictive analysis."
        ),
        "key_insights": [
            "AI improves operational efficiency.",
            "Machine learning supports predictions.",
            "Healthcare is an important AI application area."
        ]
    }


def test_writer_generates_complete_report(valid_inputs):

    agent = WriterAgent()

    result = agent.write(**valid_inputs)

    assert isinstance(result, str)
    assert "# Research Report: Artificial Intelligence" in result

    for section in agent.REQUIRED_SECTIONS:
        assert f"## {section}" in result


def test_writer_rejects_empty_topic(valid_inputs):

    agent = WriterAgent()
    valid_inputs["topic"] = ""

    with pytest.raises(ValueError, match="topic"):
        agent.write(**valid_inputs)


def test_writer_rejects_empty_research_findings(valid_inputs):

    agent = WriterAgent()
    valid_inputs["research_findings"] = []

    with pytest.raises(ValueError, match="Research findings"):
        agent.write(**valid_inputs)


def test_writer_rejects_empty_finding(valid_inputs):

    agent = WriterAgent()
    valid_inputs["research_findings"] = [""]

    with pytest.raises(ValueError, match="empty values"):
        agent.write(**valid_inputs)


def test_writer_rejects_empty_analysis(valid_inputs):

    agent = WriterAgent()
    valid_inputs["analysis"] = ""

    with pytest.raises(ValueError, match="Analysis"):
        agent.write(**valid_inputs)


def test_writer_rejects_empty_key_insights(valid_inputs):

    agent = WriterAgent()
    valid_inputs["key_insights"] = []

    with pytest.raises(ValueError, match="Key insights"):
        agent.write(**valid_inputs)


def test_writer_does_not_require_llm(valid_inputs):

    agent = WriterAgent()

    assert not hasattr(agent, "llm_client")

    result = agent.write(**valid_inputs)

    assert "## Conclusion" in result


def test_writer_handles_missing_limitations(valid_inputs):

    agent = WriterAgent()

    valid_inputs["research_findings"] = [
        "AI is increasingly used in healthcare."
    ]

    report = agent.write(**valid_inputs)

    assert "## Limitations and Research Gaps" in report
    assert "Further evidence is needed" in report
