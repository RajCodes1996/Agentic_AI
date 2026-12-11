
from dataclasses import dataclass
from datetime import date

from src.task_manager.task import Task


@dataclass
class PriorityResult:
    task_id: str
    task_title: str
    score: int
    level: str


class PriorityEngine:

    @staticmethod
    def calculate_deadline_bonus(
        due_date: date | None,
        today: date,
    ) -> int:

        if due_date is None:
            return 0

        days_remaining = (due_date - today).days

        if days_remaining < 0:
            return 5
        elif days_remaining == 0:
            return 4
        elif days_remaining <= 2:
            return 3
        elif days_remaining <= 7:
            return 2
        elif days_remaining <= 14:
            return 1

        return 0

    def calculate_priority(
        self,
        task: Task,
        today: date | None = None,
    ) -> PriorityResult:

        if today is None:
            today = date.today()

        if task.status == "completed":
            raise ValueError("Completed tasks cannot be prioritized.")

        if not 1 <= task.importance <= 5:
            raise ValueError("Importance must be between 1 and 5.")

        if not 1 <= task.urgency <= 5:
            raise ValueError("Urgency must be between 1 and 5.")

        deadline_bonus = self.calculate_deadline_bonus(
            task.due_date,
            today,
        )

        score = (
            task.importance * 2
            + task.urgency * 2
            + deadline_bonus
        )

        score = min(score, 20)

        if score >= 15:
            level = "high"
        elif score >= 9:
            level = "medium"
        else:
            level = "low"

        return PriorityResult(
            task_id=task.id,
            task_title=task.title,
            score=score,
            level=level,
        )

    def prioritize_tasks(
        self,
        tasks: list[Task],
        today: date | None = None,
    ) -> list[PriorityResult]:

        results = [
            self.calculate_priority(task, today)
            for task in tasks
            if task.status == "pending"
        ]

        return sorted(
            results,
            key=lambda result: result.score,
            reverse=True,
        )