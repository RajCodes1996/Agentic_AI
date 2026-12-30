
import pytest

from src.agents.evaluator_agent import EvaluatorAgent

@pytest.fixture
def evaluator():
    return EvaluatorAgent()

@pytest.fixture
def successful_execution():
    return {
        "goal": "Calculate and process results",
        "total_tasks": 2,
        "successful_tasks": 2,
        "failed_tasks": 0,
        "success": True,
        "results": [
            {
                "task_id": 1,
                "description": "Calculate result",
                "success": True,
                "output": {"result": 30},
                "error": None,
            },
            {
                "task_id": 2,
                "description": "Process result",
                "success": True,
                "output": {"result": "DONE"},
                "error": None,
            },
        ],
    }

def test_successful_evaluation(evaluator, successful_execution):
    result = evaluator.evaluate(successful_execution)

    assert result["status"] == "completed"
    assert result["success_rate"] == 100.0
    assert result["successful_tasks"] == 2
    assert result["failed_tasks"] == 0

def test_partial_success(evaluator, successful_execution):
    successful_execution["results"][1]["success"] = False
    successful_execution["results"][1]["error"] = "Processing failed"

    result = evaluator.evaluate(successful_execution)

    assert result["status"] == "partially_completed"
    assert result["success_rate"] == 50.0
    assert result["failed_tasks"] == 1

def test_complete_failure(evaluator, successful_execution):
    for task in successful_execution["results"]:
        task["success"] = False
        task["error"] = "Execution failed"

    result = evaluator.evaluate(successful_execution)

    assert result["status"] == "failed"
    assert result["success_rate"] == 0.0
    assert result["successful_tasks"] == 0
    assert result["failed_tasks"] == 2

def test_failed_task_details(evaluator, successful_execution):
    successful_execution["results"][0]["success"] = False
    successful_execution["results"][0]["error"] = "Calculation failed"

    result = evaluator.evaluate(successful_execution)

    assert len(result["failed_details"]) == 1
    assert result["failed_details"][0]["task_id"] == 1
    assert result["failed_details"][0]["error"] == "Calculation failed"

def test_evaluation_feedback(evaluator, successful_execution):
    result = evaluator.evaluate(successful_execution)

    assert "successfully" in result["feedback"]

def test_success_rate_calculation(evaluator, successful_execution):
    successful_execution["results"].append({
        "task_id": 3,
        "description": "Another task",
        "success": False,
        "error": "Failed",
    })

    result = evaluator.evaluate(successful_execution)

    assert result["success_rate"] == 66.67

def test_goal_is_preserved(evaluator, successful_execution):
    result = evaluator.evaluate(successful_execution)

    assert result["goal"] == "Calculate and process results"

def test_invalid_execution_input(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate("invalid")

def test_missing_results(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate({"goal": "Test"})

def test_empty_execution(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate({
            "goal": "Test",
            "results": [],
        })