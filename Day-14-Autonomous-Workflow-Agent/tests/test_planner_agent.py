import json
import pytest

from unittest.mock import Mock

from src.agents.planner_agent import PlannerAgent


@pytest.fixture
def mock_llm():
    return Mock()


@pytest.fixture
def planner(mock_llm):
    return PlannerAgent(mock_llm)


def valid_plan():
    return {
        "goal": "Calculate and summarize results",
        "tasks": [
            {
                "task_id": 1,
                "description": "Calculate the total",
                "tool_name": "calculator",
                "input_data": {"expression": "10 + 20"},
            },
            {
                "task_id": 2,
                "description": "Summarize the result",
                "tool_name": "text",
                "input_data": {"text": "The result is 30"},
            },
        ],
    }


def test_successful_plan_generation(planner, mock_llm):
    mock_llm.generate.return_value = json.dumps(valid_plan())

    result = planner.create_plan("Calculate and summarize results")

    assert result.goal == "Calculate and summarize results"
    assert len(result.tasks) == 2
    assert result.tasks[0].tool_name == "calculator"


def test_empty_goal(planner):
    with pytest.raises(ValueError):
        planner.create_plan("")


def test_whitespace_goal(planner):
    with pytest.raises(ValueError):
        planner.create_plan("   ")


def test_invalid_max_tasks(mock_llm):
    with pytest.raises(ValueError):
        PlannerAgent(mock_llm, max_tasks=10)


def test_markdown_json_response(planner, mock_llm):
    response = f"```json\n{json.dumps(valid_plan())}\n```"
    mock_llm.generate.return_value = response

    result = planner.create_plan("Calculate and summarize")

    assert len(result.tasks) == 2


def test_invalid_json_response(planner, mock_llm):
    mock_llm.generate.return_value = "This is not JSON"

    with pytest.raises(RuntimeError, match="invalid workflow plan"):
        planner.create_plan("Create a workflow")


def test_unsupported_tool(planner, mock_llm):
    data = valid_plan()
    data["tasks"][0]["tool_name"] = "terminal"

    mock_llm.generate.return_value = json.dumps(data)

    with pytest.raises(ValueError, match="Unsupported tool"):
        planner.create_plan("Create a workflow")


def test_too_many_tasks(planner, mock_llm):
    data = valid_plan()

    data["tasks"] = [
        {
            "task_id": i,
            "description": f"Task number {i}",
            "tool_name": "text",
            "input_data": {},
        }
        for i in range(1, 10)
    ]

    mock_llm.generate.return_value = json.dumps(data)

    with pytest.raises(RuntimeError):
        planner.create_plan("Create a workflow")


def test_empty_llm_response(planner, mock_llm):
    mock_llm.generate.return_value = ""

    with pytest.raises(ValueError):
        planner.create_plan("Create a workflow")


def test_llm_receives_system_prompt(planner, mock_llm):
    mock_llm.generate.return_value = json.dumps(valid_plan())

    planner.create_plan("Calculate and summarize")

    mock_llm.generate.assert_called_once()

    kwargs = mock_llm.generate.call_args.kwargs

    assert "Available tools" in kwargs["system_prompt"]
    assert kwargs["temperature"] == 0.1