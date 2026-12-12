
from datetime import date, datetime

from src.database.database import Database
from src.task_manager.task import Task


class TaskRepository:

    def __init__(self, database: Database):
        self.database = database

    @staticmethod
    def _row_to_task(row):
        if row is None:
            return None

        return Task(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            due_date=(
                date.fromisoformat(row["due_date"])
                if row["due_date"] else None
            ),
            estimated_minutes=row["estimated_minutes"],
            importance=row["importance"],
            urgency=row["urgency"],
            parent_task_id=row["parent_task_id"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def create(self, task: Task) -> Task:
        with self.database.get_connection() as connection:
            connection.execute(
                """
                INSERT INTO tasks (
                    id, title, description, due_date,
                    estimated_minutes, importance, urgency,
                    parent_task_id, status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.id,
                    task.title,
                    task.description,
                    task.due_date.isoformat() if task.due_date else None,
                    task.estimated_minutes,
                    task.importance,
                    task.urgency,
                    task.parent_task_id,
                    task.status,
                    task.created_at.isoformat(),
                ),
            )

        return task

    def get_by_id(self, task_id: str) -> Task | None:
        with self.database.get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()

        return self._row_to_task(row)

    def get_all(self) -> list[Task]:
        with self.database.get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM tasks ORDER BY created_at"
            ).fetchall()

        return [self._row_to_task(row) for row in rows]

    def update(self, task: Task) -> Task:
        with self.database.get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE tasks
                SET title = ?,
                    description = ?,
                    due_date = ?,
                    estimated_minutes = ?,
                    importance = ?,
                    urgency = ?,
                    parent_task_id = ?,
                    status = ?
                WHERE id = ?
                """,
                (
                    task.title,
                    task.description,
                    task.due_date.isoformat() if task.due_date else None,
                    task.estimated_minutes,
                    task.importance,
                    task.urgency,
                    task.parent_task_id,
                    task.status,
                    task.id,
                ),
            )

            if cursor.rowcount == 0:
                raise ValueError(f"Task not found: {task.id}")

        return task

    def delete(self, task_id: str) -> bool:
        with self.database.get_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,),
            )

        return cursor.rowcount > 0