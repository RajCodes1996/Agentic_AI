
from src.models.agent_models import (
    AgentPlan,
    InsightResult,
    ReviewResult,
)


def test_agent_plan_creation():
    plan = AgentPlan(
        objective="Analyze sales data",
        steps=["Inspect data", "Identify trends", "Generate report"],
    )

    assert plan.objective == "Analyze sales data"
    assert len(plan.steps) == 3


def test_agent_plan_default_steps():
    plan = AgentPlan(objective="Analyze dataset")

    assert plan.steps == []


def test_insight_result_creation():
    result = InsightResult(
        key_findings=["Revenue increased"],
        recommendations=["Expand the product line"],
    )

    assert "Revenue increased" in result.key_findings
    assert len(result.recommendations) == 1


def test_insight_result_default_values():
    result = InsightResult()

    assert result.key_findings == []
    assert result.recommendations == []


def test_review_result_approved():
    result = ReviewResult(
        approved=True,
        feedback="The report is accurate.",
    )

    assert result.approved is True


def test_review_result_rejected():
    result = ReviewResult(
        approved=False,
        feedback="More detail is required.",
        suggestions=["Add supporting metrics"],
    )

    assert result.approved is False
    assert len(result.suggestions) == 1