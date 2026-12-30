
import pytest

from unittest.mock import Mock

from pydantic import ValidationError

from src.agents.executor_agent import ExecutorAgent
from src.models.workflow_models import WorkflowPlan


@pytest.fixture
def registry():
    tool_registry = Mock()

    tool_registry.execute.return_value = {
        "success": True,
        "result": 30,
    }

    return tool_registry


@pytest.fixture
def executor(registry):
    return ExecutorAgent(registry)


@pytest.fixture
def plan():
    return WorkflowPlan(
        goal="Calculate and process a result",
        tasks=[
            {
                "task_id": 1,
                "description": "Calculate the result",
                "tool_name": "calculator",
                "input_data": {"expression": "10 + 20"},
            },
            {
                "task_id": 2,
                "description": "Process the result",
                "tool_name": "text",
                "input_data": {
                    "text": "Result is 30",
                    "operation": "uppercase",
                },
            },
        ],
    )


def test_successful_plan_execution(executor, plan, registry):
    result = executor.execute_plan(plan)

    assert result["success"] is True
    assert result["total_tasks"] == 2
    assert result["successful_tasks"] == 2
    assert result["failed_tasks"] == 0


def test_all_tasks_are_executed(executor, plan, registry):
    executor.execute_plan(plan)

    assert registry.execute.call_count == 2


def test_task_results_are_recorded(executor, plan):
    result = executor.execute_plan(plan)

    assert len(result["results"]) == 2
    assert result["results"][0]["success"] is True
    assert result["results"][0]["output"]["result"] == 30


def test_failed_task_is_recorded(executor, plan, registry):
    registry.execute.side_effect = [
        ValueError("Calculation failed"),
        ValueError("Calculation failed"),
        {"success": True, "result": 30},
    ]

    result = executor.execute_plan(plan)

    assert result["failed_tasks"] == 1
    assert result["successful_tasks"] == 1
    assert result["success"] is False
    assert result["results"][0]["error"] == "Calculation failed"


def test_execution_continues_after_failure(executor, plan, registry):
    registry.execute.side_effect = [
        ValueError("First task failed"),
        ValueError("First task failed"),
        {"success": True, "result": 30},
    ]

    result = executor.execute_plan(plan)

    assert len(result["results"]) == 2
    assert registry.execute.call_count == 3
    assert result["results"][0]["success"] is False
    assert result["results"][1]["success"] is True


def test_retry_success(registry, plan):
    registry.execute.side_effect = [
        ValueError("Temporary failure"),
        {"success": True, "result": 30},
        {"success": True, "result": "DONE"},
    ]

    executor = ExecutorAgent(registry, max_retries=1)

    result = executor.execute_plan(plan)

    assert result["results"][0]["success"] is True
    assert result["results"][0]["attempts"] == 2


def test_retry_limit_exhausted(registry, plan):
    registry.execute.side_effect = ValueError("Persistent failure")

    executor = ExecutorAgent(registry, max_retries=1)

    result = executor.execute_plan(plan)

    assert result["results"][0]["success"] is False
    assert result["results"][0]["attempts"] == 2
    assert result["failed_tasks"] == 2


def test_no_retry_when_disabled(registry, plan):
    registry.execute.side_effect = ValueError("Failure")

    executor = ExecutorAgent(registry, max_retries=0)

    result = executor.execute_plan(plan)

    assert result["results"][0]["attempts"] == 1
    assert registry.execute.call_count == 2


def test_invalid_retry_configuration(registry):
    with pytest.raises(ValueError):
        ExecutorAgent(registry, max_retries=-1)


def test_empty_plan_rejected():
    with pytest.raises(ValidationError):
        WorkflowPlan(
            goal="Empty workflow",
            tasks=[],
        )
