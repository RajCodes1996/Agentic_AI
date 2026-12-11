from datetime import date

from src.task_manager.task import Task

class TaskService:

    def __init__(self):
        self.tasks: dict[str, Task] = {}

    def create_task(
        self,
        title: str,
        description: str = "",
        due_date: date | None = None,
        estimated_minutes: int = 30,
        importance: int = 3,
        urgency: int = 3,
        parent_task_id: str | None = None,
    ) -> Task:

        if not title or not title.strip():
            raise ValueError("Task title cannot be empty.")

        if estimated_minutes <= 0:
            raise ValueError("Estimated minutes must be positive.")

        if due_date is not None and not isinstance(due_date, date):
            raise ValueError("Due date must be a date object.")

        if (
            not isinstance(importance, int)
            or isinstance(importance, bool)
            or not 1 <= importance <= 5
        ):
            raise ValueError(
                "Importance must be an integer between 1 and 5."
            )

        if (
            not isinstance(urgency, int)
            or isinstance(urgency, bool)
            or not 1 <= urgency <= 5
        ):
            raise ValueError(
                "Urgency must be an integer between 1 and 5."
            )

        if parent_task_id is not None:
            parent = self.get_task(parent_task_id)
            if parent.parent_task_id is not None:
                raise ValueError("Nested subtasks are not supported.")

        task = Task(
            title=title.strip(),
            description=description,
            due_date=due_date,
            estimated_minutes=estimated_minutes,
            importance=importance,
            urgency=urgency,
            parent_task_id=parent_task_id,
        )

        self.tasks[task.id] = task
        return task

    def get_task(self, task_id: str) -> Task:
        if task_id not in self.tasks:
            raise KeyError("Task not found.")

        return self.tasks[task_id]

    def get_all_tasks(self) -> list[Task]:
        return list(self.tasks.values())

    def update_task(self, task_id: str, **updates) -> Task:

        task = self.get_task(task_id)

        allowed_fields = {
            "title",
            "description",
            "due_date",
            "estimated_minutes",
            "importance",
            "urgency",
        }

        for field, value in updates.items():

            if field not in allowed_fields:
                raise ValueError(f"Cannot update field: {field}")

            if field == "title":
                if not isinstance(value, str) or not value.strip():
                    raise ValueError("Task title cannot be empty.")
                value = value.strip()

            if field == "description" and not isinstance(value, str):
                raise ValueError("Description must be a string.")

            if field == "due_date":
                if value is not None and not isinstance(value, date):
                    raise ValueError("Due date must be a date object.")

            if field == "estimated_minutes":
                if (
                    not isinstance(value, int)
                    or isinstance(value, bool)
                    or value <= 0
                ):
                    raise ValueError("Estimated minutes must be positive.")

            if field in {"importance", "urgency"}:
                if (
                    not isinstance(value, int)
                    or isinstance(value, bool)
                    or not 1 <= value <= 5
                ):
                    raise ValueError(
                        f"{field.capitalize()} must be an integer between 1 and 5."
                    )

            setattr(task, field, value)

        return task

    def complete_task(self, task_id: str) -> Task:
        task = self.get_task(task_id)
        task.status = "completed"
        return task

    def delete_task(self, task_id: str) -> bool:
        self.get_task(task_id)
        del self.tasks[task_id]
        return True

    def get_pending_tasks(self) -> list[Task]:
        return [
            task for task in self.tasks.values()
            if task.status == "pending"
        ]

    def get_completed_tasks(self) -> list[Task]:
        return [
            task for task in self.tasks.values()
            if task.status == "completed"
        ]