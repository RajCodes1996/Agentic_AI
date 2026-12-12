
import pytest
from datetime import date

from src.task_manager.task_service import TaskService
from src.database.database import Database
from src.database.task_repository import TaskRepository

@pytest.fixture
def service(tmp_path):
    database = Database(str(tmp_path / "test.db"))
    repository = TaskRepository(database)

    yield TaskService(repository)

    database.close()

def test_create_task(service):
    task = service.create_task("Learn Python")

    assert task.title == "Learn Python"
    assert task.status == "pending"
    assert task.estimated_minutes == 30

def test_create_task_with_details(service):
    task = service.create_task(
        title="Prepare interview",
        description="Revise Python and ML",
        due_date=date(2026, 12, 20),
        estimated_minutes=120,
    )

    assert task.description == "Revise Python and ML"
    assert task.due_date == date(2026, 12, 20)
    assert task.estimated_minutes == 120

def test_create_task_empty_title(service):
    with pytest.raises(ValueError):
        service.create_task("   ")

def test_create_task_invalid_estimated_time(service):
    with pytest.raises(ValueError):
        service.create_task("Learn Python", estimated_minutes=0)

def test_get_task(service):
    task = service.create_task("Study AI")

    result = service.get_task(task.id)

    assert result.id == task.id

def test_get_all_tasks(service):
    service.create_task("Task 1")
    service.create_task("Task 2")

    assert len(service.get_all_tasks()) == 2

def test_update_task(service):
    task = service.create_task("Learn Python")

    updated = service.update_task(
        task.id,
        title="Learn Machine Learning",
    )

    assert updated.title == "Learn Machine Learning"

def test_complete_task(service):
    task = service.create_task("Finish project")

    completed = service.complete_task(task.id)

    assert completed.status == "completed"

def test_delete_task(service):
    task = service.create_task("Temporary task")

    result = service.delete_task(task.id)

    assert result is True
    assert len(service.get_all_tasks()) == 0

def test_get_pending_and_completed_tasks(service):
    service.create_task("Pending task")
    task = service.create_task("Completed task")

    service.complete_task(task.id)

    assert len(service.get_pending_tasks()) == 1
    assert len(service.get_completed_tasks()) == 1

def test_get_nonexistent_task(service):
    with pytest.raises(KeyError):
        service.get_task("invalid-id")

def test_update_invalid_field(service):
    task = service.create_task("Learn Python")

    with pytest.raises(ValueError):
        service.update_task(task.id, status="completed")

def test_update_invalid_estimated_time(service):
    task = service.create_task("Learn Python")

    with pytest.raises(ValueError):
        service.update_task(task.id, estimated_minutes=-10)