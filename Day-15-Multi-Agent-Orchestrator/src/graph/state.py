
from typing import TypedDict, Any


class OrchestratorState(TypedDict, total=False):
    """Shared state for the multi-agent orchestration workflow."""

    goal: str
    dataframe: Any

    dataset_summary: dict
    plan: dict
    insights: dict

    report: str

    review_approved: bool
    review_feedback: str
    review_attempts: int

    final_output: str
    errors: list[str]
