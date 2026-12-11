
import pytest

from src.task_manager.task_service import TaskService
from src.task_breakdown.breakdown_engine import TaskBreakdownEngine


@pytest.fixture
def setup_engine():
    service = TaskService()
    engine = TaskBreakdownEngine(service)

    parent = service.create_task(
        title="Build a Machine Learning project"
    )

    return service, engine, parent


def test_add_subtask(setup_engine):
    service, engine, parent = setup_engine

    subtask = engine.add_subtask(
        parent.id,
        "Download dataset",
    )

    assert subtask.title == "Download dataset"
    assert subtask.parent_task_id == parent.id


def test_add_multiple_subtasks(setup_engine):
    service, engine, parent = setup_engine

    engine.add_subtask(parent.id, "Download dataset")
    engine.add_subtask(parent.id, "Perform EDA")
    engine.add_subtask(parent.id, "Train model")

    subtasks = engine.get_subtasks(parent.id)

    assert len(subtasks) == 3


def test_get_subtasks_only_for_selected_parent(setup_engine):
    service, engine, parent = setup_engine

    another_parent = service.create_task("Build another project")

    engine.add_subtask(parent.id, "Task A")
    engine.add_subtask(another_parent.id, "Task B")

    subtasks = engine.get_subtasks(parent.id)

    assert len(subtasks) == 1
    assert subtasks[0].title == "Task A"


def test_subtask_progress(setup_engine):
    service, engine, parent = setup_engine

    first = engine.add_subtask(parent.id, "Task 1")
    engine.add_subtask(parent.id, "Task 2")
    engine.add_subtask(parent.id, "Task 3")

    service.complete_task(first.id)

    progress = engine.calculate_progress(parent.id)

    assert progress["total"] == 3
    assert progress["completed"] == 1
    assert progress["pending"] == 2
    assert progress["percentage"] == 33.33


def test_zero_subtask_progress(setup_engine):
    service, engine, parent = setup_engine

    progress = engine.calculate_progress(parent.id)

    assert progress["total"] == 0
    assert progress["completed"] == 0
    assert progress["pending"] == 0
    assert progress["percentage"] == 0.0


def test_all_subtasks_completed(setup_engine):
    service, engine, parent = setup_engine

    first = engine.add_subtask(parent.id, "Task 1")
    second = engine.add_subtask(parent.id, "Task 2")

    service.complete_task(first.id)
    service.complete_task(second.id)

    progress = engine.calculate_progress(parent.id)

    assert progress["completed"] == 2
    assert progress["percentage"] == 100.0


def test_get_breakdown(setup_engine):
    service, engine, parent = setup_engine

    engine.add_subtask(parent.id, "Download dataset")
    engine.add_subtask(parent.id, "Train model")

    result = engine.get_breakdown(parent.id)

    assert result["parent"].id == parent.id
    assert len(result["subtasks"]) == 2
    assert result["progress"]["total"] == 2


def test_invalid_parent_id(setup_engine):
    service, engine, parent = setup_engine

    with pytest.raises(KeyError):
        engine.add_subtask("invalid-id", "Some task")


def test_nested_subtasks_not_allowed(setup_engine):
    service, engine, parent = setup_engine

    child = engine.add_subtask(parent.id, "Child task")

    with pytest.raises(ValueError):
        engine.add_subtask(child.id, "Nested child")


def test_cannot_add_subtask_to_completed_parent(setup_engine):
    service, engine, parent = setup_engine

    service.complete_task(parent.id)

    with pytest.raises(ValueError):
        engine.add_subtask(parent.id, "New subtask")
