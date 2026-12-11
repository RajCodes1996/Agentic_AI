
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from src.task_manager.task import Task
from src.prioritization.priority_engine import PriorityEngine


@dataclass
class ScheduleItem:
    task_id: str
    task_title: str
    start_time: datetime
    end_time: datetime
    duration_minutes: int
    priority_score: int
    priority_level: str


class SchedulingEngine:

    def __init__(self, priority_engine: PriorityEngine | None = None):
        self.priority_engine = priority_engine or PriorityEngine()

    def generate_schedule(
        self,
        tasks: list[Task],
        start_time: datetime,
        available_minutes: int,
        today: date | None = None,
    ) -> dict:

        if not isinstance(start_time, datetime):
            raise ValueError("Start time must be a datetime object.")

        if (
            not isinstance(available_minutes, int)
            or isinstance(available_minutes, bool)
            or available_minutes <= 0
        ):
            raise ValueError("Available minutes must be a positive integer.")

        # Identify parent tasks that already have subtasks.
        parent_ids = {
            task.parent_task_id
            for task in tasks
            if task.parent_task_id is not None
        }

        # Schedule leaf tasks, not both a parent and its subtasks.
        eligible_tasks = [
            task for task in tasks
            if task.status == "pending"
            and task.id not in parent_ids
        ]

        prioritized_tasks = self.priority_engine.prioritize_tasks(
            eligible_tasks,
            today=today,
        )

        task_lookup = {
            task.id: task for task in eligible_tasks
        }

        current_time = start_time
        remaining_minutes = available_minutes

        schedule = []
        unscheduled = []

        for result in prioritized_tasks:
            task = task_lookup[result.task_id]
            duration = task.estimated_minutes

            if duration <= remaining_minutes:
                end_time = current_time + timedelta(minutes=duration)

                schedule.append(
                    ScheduleItem(
                        task_id=task.id,
                        task_title=task.title,
                        start_time=current_time,
                        end_time=end_time,
                        duration_minutes=duration,
                        priority_score=result.score,
                        priority_level=result.level,
                    )
                )

                current_time = end_time
                remaining_minutes -= duration

            else:
                unscheduled.append(task)

        return {
            "schedule": schedule,
            "unscheduled": unscheduled,
            "total_scheduled_minutes": available_minutes - remaining_minutes,
            "remaining_minutes": remaining_minutes,
        }
