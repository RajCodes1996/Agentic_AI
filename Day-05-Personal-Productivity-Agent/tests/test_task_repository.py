
from datetime import date, datetime

import pytest

from src.database.database import Database
from src.database.task_repository import TaskRepository
from src.task_manager.task import Task


@pytest.fixture
def repository():
    database = Database(":memory:")
    yield TaskRepository(database)
    database.close()


def create_sample_task():
    return Task(
        title="Learn SQLite",
        description="Implement persistent storage",
        due_date=date(2026, 12, 20),
        estimated_minutes=60,
        importance=5,
        urgency=4,
    )


def test_create_task(repository):
    task = create_sample_task()

    saved_task = repository.create(task)

    assert saved_task.id == task.id
    assert repository.get_by_id(task.id).title == "Learn SQLite"


def test_get_nonexistent_task(repository):
    assert repository.get_by_id("unknown-id") is None


def test_get_all_tasks(repository):
    task1 = create_sample_task()
    task2 = Task(title="Build dashboard")

    repository.create(task1)
    repository.create(task2)

    assert len(repository.get_all()) == 2


def test_update_task(repository):
    task = repository.create(create_sample_task())

    task.title = "Learn Advanced SQLite"
    task.status = "completed"

    repository.update(task)

    updated = repository.get_by_id(task.id)

    assert updated.title == "Learn Advanced SQLite"
    assert updated.status == "completed"


def test_delete_task(repository):
    task = repository.create(create_sample_task())

    assert repository.delete(task.id) is True
    assert repository.get_by_id(task.id) is None


def test_delete_nonexistent_task(repository):
    assert repository.delete("unknown-id") is False


def test_date_and_datetime_conversion(repository):
    task = create_sample_task()

    repository.create(task)
    retrieved = repository.get_by_id(task.id)

    assert retrieved.due_date == date(2026, 12, 20)
    assert isinstance(retrieved.created_at, datetime)
    assert retrieved.created_at == task.created_at
