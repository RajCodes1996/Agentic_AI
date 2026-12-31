
from pydantic import BaseModel, Field


class AgentPlan(BaseModel):
    """Structured execution plan created by the Planner Agent."""

    objective: str
    steps: list[str] = Field(default_factory=list)


class InsightResult(BaseModel):
    """Structured business insights from the Insight Agent."""

    key_findings: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class ReviewResult(BaseModel):
    """Structured quality review from the Reviewer Agent."""

    approved: bool
    feedback: str = ""
    suggestions: list[str] = Field(default_factory=list)
