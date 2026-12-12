
import pytest
from datetime import date, timedelta

from src.task_manager.task_service import TaskService
from src.prioritization.priority_engine import PriorityEngine
from src.database.database import Database
from src.database.task_repository import TaskRepository


@pytest.fixture
def service(tmp_path):
    database = Database(str(tmp_path / "test.db"))
    repository = TaskRepository(database)

    yield TaskService(repository)

    database.close()


@pytest.fixture
def engine():
    return PriorityEngine()


def test_high_priority_task(service, engine):
    task = service.create_task(
        "Submit project",
        importance=5,
        urgency=5,
        due_date=date(2026, 12, 11),
    )

    result = engine.calculate_priority(
        task,
        today=date(2026, 12, 11),
    )

    assert result.score == 20
    assert result.level == "high"


def test_medium_priority_task(service, engine):
    task = service.create_task(
        "Read research paper",
        importance=4,
        urgency=3,
    )

    result = engine.calculate_priority(task)

    assert result.score == 14
    assert result.level == "medium"


def test_low_priority_task(service, engine):
    task = service.create_task(
        "Organize desk",
        importance=1,
        urgency=1,
    )

    result = engine.calculate_priority(task)

    assert result.score == 4
    assert result.level == "low"


def test_overdue_task_bonus(service, engine):
    task = service.create_task(
        "Submit assignment",
        importance=3,
        urgency=3,
        due_date=date(2026, 12, 10),
    )

    result = engine.calculate_priority(
        task,
        today=date(2026, 12, 11),
    )

    assert result.score == 17
    assert result.level == "high"


def test_deadline_bonus_today(service, engine):
    task = service.create_task(
        "Finish report",
        importance=3,
        urgency=3,
        due_date=date(2026, 12, 11),
    )

    result = engine.calculate_priority(
        task,
        today=date(2026, 12, 11),
    )

    assert result.score == 16


def test_deadline_bonus_within_two_days(service, engine):
    task = service.create_task(
        "Prepare presentation",
        importance=3,
        urgency=3,
        due_date=date(2026, 12, 13),
    )

    result = engine.calculate_priority(
        task,
        today=date(2026, 12, 11),
    )

    assert result.score == 15


def test_no_deadline_bonus(service, engine):
    task = service.create_task(
        "Learn Python",
        importance=3,
        urgency=3,
    )

    result = engine.calculate_priority(
        task,
        today=date(2026, 12, 11),
    )

    assert result.score == 12


def test_completed_task_cannot_be_prioritized(service, engine):
    task = service.create_task("Completed task")

    service.complete_task(task.id)

    # Retrieve the latest persisted task state.
    task = service.get_task(task.id)

    with pytest.raises(ValueError):
        engine.calculate_priority(task)


def test_tasks_are_sorted_by_priority(service, engine):
    low = service.create_task(
        "Low task",
        importance=1,
        urgency=1,
    )

    high = service.create_task(
        "High task",
        importance=5,
        urgency=5,
    )

    results = engine.prioritize_tasks(
        [low, high],
        today=date(2026, 12, 11),
    )

    assert results[0].task_title == "High task"
    assert results[1].task_title == "Low task"


def test_completed_tasks_are_excluded_from_ranking(service, engine):
    pending = service.create_task("Pending task")
    completed = service.create_task("Completed task")

    service.complete_task(completed.id)

    # Refresh the completed task from SQLite.
    completed = service.get_task(completed.id)

    results = engine.prioritize_tasks(
        [pending, completed],
        today=date(2026, 12, 11),
    )

    assert len(results) == 1
    assert results[0].task_id == pending.id


def test_invalid_importance_rejected(service):
    with pytest.raises(ValueError):
        service.create_task("Invalid task", importance=6)


def test_invalid_urgency_rejected(service):
    with pytest.raises(ValueError):
        service.create_task("Invalid task", urgency=0)


def test_invalid_importance_update_rejected(service):
    task = service.create_task("Valid task")

    with pytest.raises(ValueError):
        service.update_task(task.id, importance=10)