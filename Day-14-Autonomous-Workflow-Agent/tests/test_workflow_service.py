
import pytest
from unittest.mock import Mock

from src.services.workflow_service import WorkflowService
from src.models.workflow_models import WorkflowPlan, WorkflowTask


@pytest.fixture
def service():
    planner = Mock()
    executor = Mock()

    planner.create_plan.return_value = WorkflowPlan(
        goal="Calculate 10 + 20",
        tasks=[
            WorkflowTask(
                task_id=1,
                description="Calculate the sum",
                tool_name="calculator",
                input_data={"expression": "10 + 20"},
            )
        ],
    )

    executor.execute_plan.return_value = {
        "goal": "Calculate 10 + 20",
        "total_tasks": 1,
        "successful_tasks": 1,
        "failed_tasks": 0,
        "success": True,
        "results": [
            {
                "task_id": 1,
                "description": "Calculate the sum",
                "tool_name": "calculator",
                "success": True,
                "attempts": 1,
                "output": {"result": 30},
                "error": None,
            }
        ],
    }

    return WorkflowService(planner, executor)


def test_complete_workflow(service):
    result = service.run("Calculate 10 + 20")

    assert result["evaluation"]["status"] == "completed"
    assert result["evaluation"]["success_rate"] == 100.0


def test_planner_is_called(service):
    service.run("Calculate 10 + 20")

    service.planner.create_plan.assert_called_once_with(
        "Calculate 10 + 20"
    )


def test_executor_is_called(service):
    service.run("Calculate 10 + 20")

    service.executor.execute_plan.assert_called_once()


def test_plan_is_returned(service):
    result = service.run("Calculate 10 + 20")

    assert result["plan"]["goal"] == "Calculate 10 + 20"


def test_execution_results_are_returned(service):
    result = service.run("Calculate 10 + 20")

    assert result["execution"]["successful_tasks"] == 1


def test_evaluation_results_are_returned(service):
    result = service.run("Calculate 10 + 20")

    assert result["evaluation"]["status"] == "completed"


def test_empty_goal_is_rejected(service):
    with pytest.raises(ValueError):
        service.run("")


def test_whitespace_goal_is_rejected(service):
    with pytest.raises(ValueError):
        service.run("   ")
