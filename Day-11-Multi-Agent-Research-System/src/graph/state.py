
from typing import TypedDict


class ResearchState(TypedDict, total=False):

    # User input
    topic: str
    provider: str

    # Planner Agent
    research_plan: list[str]

    # Research Agent
    research_findings: list[str]
    sources: list[dict[str, str]]

    # Analysis Agent
    analysis: str
    key_insights: list[str]

    # Report Writer Agent
    report: str

    # Reviewer Agent
    review_feedback: str
    review_approved: bool

    # Workflow control
    revision_count: int
    final_report: str
    error: str
