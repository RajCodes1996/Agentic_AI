
from src.graph.state import ResearchState


def test_research_state_fields():

    expected_fields = {
        "topic",
        "provider",
        "research_plan",
        "research_findings",
        "sources",
        "analysis",
        "key_insights",
        "report",
        "review_feedback",
        "review_approved",
        "revision_count",
        "final_report",
        "error"
    }

    assert set(ResearchState.__annotations__.keys()) == expected_fields


def test_research_state_can_hold_data():

    state: ResearchState = {
        "topic": "Artificial Intelligence",
        "provider": "groq",
        "research_plan": [
            "Research AI fundamentals",
            "Research AI applications"
        ],
        "research_findings": [],
        "sources": [],
        "revision_count": 0
    }

    assert state["topic"] == "Artificial Intelligence"
    assert state["provider"] == "groq"
    assert len(state["research_plan"]) == 2
    assert state["revision_count"] == 0

