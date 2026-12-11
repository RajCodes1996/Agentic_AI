
from src.task_manager.task_service import TaskService
from src.task_manager.task import Task


class TaskBreakdownEngine:

    def __init__(self, task_service: TaskService):
        self.task_service = task_service

    def add_subtask(
        self,
        parent_task_id: str,
        title: str,
        description: str = "",
        estimated_minutes: int = 30,
        importance: int = 3,
        urgency: int = 3,
    ) -> Task:

        parent = self.task_service.get_task(parent_task_id)

        if parent.status == "completed":
            raise ValueError(
                "Cannot add subtasks to a completed task."
            )

        return self.task_service.create_task(
            title=title,
            description=description,
            estimated_minutes=estimated_minutes,
            importance=importance,
            urgency=urgency,
            parent_task_id=parent_task_id,
        )

    def get_subtasks(self, parent_task_id: str) -> list[Task]:

        self.task_service.get_task(parent_task_id)

        return [
            task
            for task in self.task_service.get_all_tasks()
            if task.parent_task_id == parent_task_id
        ]

    def calculate_progress(self, parent_task_id: str) -> dict:

        subtasks = self.get_subtasks(parent_task_id)

        total = len(subtasks)
        completed = sum(
            1 for task in subtasks
            if task.status == "completed"
        )

        percentage = (
            (completed / total) * 100
            if total > 0
            else 0.0
        )

        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "percentage": round(percentage, 2),
        }

    def get_breakdown(self, parent_task_id: str) -> dict:

        parent = self.task_service.get_task(parent_task_id)
        subtasks = self.get_subtasks(parent_task_id)
        progress = self.calculate_progress(parent_task_id)

        return {
            "parent": parent,
            "subtasks": subtasks,
            "progress": progress,
        }
