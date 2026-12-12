
import pytest
from datetime import date, datetime

from src.task_manager.task_service import TaskService
from src.scheduler.scheduling_engine import SchedulingEngine
from src.database.database import Database
from src.database.task_repository import TaskRepository


@pytest.fixture
def setup_scheduler(tmp_path):
    database = Database(str(tmp_path / "test.db"))
    repository = TaskRepository(database)

    service = TaskService(repository)
    scheduler = SchedulingEngine()

    start_time = datetime(2026, 12, 11, 9, 0)

    yield service, scheduler, start_time

    database.close()


def test_generate_schedule(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    service.create_task(
        "Complete Python project",
        estimated_minutes=120,
        importance=5,
        urgency=5,
    )

    service.create_task(
        "Prepare interview",
        estimated_minutes=60,
        importance=4,
        urgency=3,
    )

    result = scheduler.generate_schedule(
        service.get_all_tasks(),
        start_time,
        available_minutes=240,
        today=date(2026, 12, 11),
    )

    assert len(result["schedule"]) == 2
    assert result["total_scheduled_minutes"] == 180
    assert result["remaining_minutes"] == 60


def test_schedule_ordered_by_priority(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    service.create_task(
        "Low priority task",
        estimated_minutes=30,
        importance=1,
        urgency=1,
    )

    service.create_task(
        "High priority task",
        estimated_minutes=30,
        importance=5,
        urgency=5,
    )

    result = scheduler.generate_schedule(
        service.get_all_tasks(),
        start_time,
        120,
        today=date(2026, 12, 11),
    )

    assert result["schedule"][0].task_title == "High priority task"


def test_schedule_time_slots_are_contiguous(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    service.create_task("Task 1", estimated_minutes=30)
    service.create_task("Task 2", estimated_minutes=45)

    result = scheduler.generate_schedule(
        service.get_all_tasks(),
        start_time,
        120,
    )

    first = result["schedule"][0]
    second = result["schedule"][1]

    assert first.start_time == start_time
    assert first.end_time == second.start_time


def test_task_that_does_not_fit_is_unscheduled(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    service.create_task(
        "Long task",
        estimated_minutes=180,
        importance=5,
        urgency=5,
    )

    result = scheduler.generate_schedule(
        service.get_all_tasks(),
        start_time,
        available_minutes=120,
    )

    assert len(result["schedule"]) == 0
    assert len(result["unscheduled"]) == 1


def test_completed_tasks_are_not_scheduled(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    task = service.create_task("Completed task")
    service.complete_task(task.id)

    result = scheduler.generate_schedule(
        service.get_all_tasks(),
        start_time,
        120,
    )

    assert len(result["schedule"]) == 0


def test_empty_task_list(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    result = scheduler.generate_schedule(
        [],
        start_time,
        120,
    )

    assert result["schedule"] == []
    assert result["unscheduled"] == []
    assert result["remaining_minutes"] == 120


def test_invalid_available_minutes(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    with pytest.raises(ValueError):
        scheduler.generate_schedule(
            [],
            start_time,
            0,
        )


def test_invalid_start_time(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    with pytest.raises(ValueError):
        scheduler.generate_schedule(
            [],
            "9:00 AM",
            120,
        )


def test_subtasks_are_scheduled_instead_of_parent(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    parent = service.create_task(
        "Build ML project",
        estimated_minutes=240,
    )

    service.create_task(
        "Download dataset",
        estimated_minutes=30,
        parent_task_id=parent.id,
    )

    service.create_task(
        "Train model",
        estimated_minutes=60,
        parent_task_id=parent.id,
    )

    result = scheduler.generate_schedule(
        service.get_all_tasks(),
        start_time,
        180,
    )

    scheduled_titles = [
        item.task_title for item in result["schedule"]
    ]

    assert "Build ML project" not in scheduled_titles
    assert "Download dataset" in scheduled_titles
    assert "Train model" in scheduled_titles


def test_schedule_respects_available_time(setup_scheduler):
    service, scheduler, start_time = setup_scheduler

    service.create_task("Task 1", estimated_minutes=60)
    service.create_task("Task 2", estimated_minutes=60)
    service.create_task("Task 3", estimated_minutes=60)

    result = scheduler.generate_schedule(
        service.get_all_tasks(),
        start_time,
        available_minutes=120,
    )

    assert result["total_scheduled_minutes"] == 120
    assert result["remaining_minutes"] == 0
    assert len(result["unscheduled"]) == 1
