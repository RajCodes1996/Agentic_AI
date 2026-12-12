
import json
from datetime import date, datetime

from src.task_manager.task_service import TaskService
from src.prioritization.priority_engine import PriorityEngine
from src.scheduler.scheduling_engine import SchedulingEngine
from src.task_breakdown.breakdown_engine import TaskBreakdownEngine
from src.llm.llm_client import LLMClient


class ProductivityAgent:
    """
    Central orchestrator for the Personal Productivity Agent.

    Coordinates task management, prioritization, task breakdown,
    scheduling, and LLM-powered productivity insights.
    """

    def __init__(
        self,
        task_service: TaskService,
        llm_client: LLMClient,
    ):
        if task_service is None:
            raise ValueError("TaskService is required.")

        if llm_client is None:
            raise ValueError("LLMClient is required.")

        self.task_service = task_service
        self.llm_client = llm_client

        self.priority_engine = PriorityEngine()

        self.scheduler = SchedulingEngine(
            priority_engine=self.priority_engine
        )

        self.breakdown_engine = TaskBreakdownEngine(
            task_service=self.task_service
        )

    # --------------------------------------------------
    # TASK MANAGEMENT
    # --------------------------------------------------

    def create_task(self, **task_data):
        """Create and persist a new task."""

        return self.task_service.create_task(**task_data)

    def get_task(self, task_id: str):
        """Retrieve a task by ID."""

        return self.task_service.get_task(task_id)

    def list_tasks(self, status: str = "all"):
        """Retrieve tasks filtered by status."""

        if status == "all":
            return self.task_service.get_all_tasks()

        if status == "pending":
            return self.task_service.get_pending_tasks()

        if status == "completed":
            return self.task_service.get_completed_tasks()

        raise ValueError(
            "Status must be 'all', 'pending', or 'completed'."
        )

    def complete_task(self, task_id: str):
        """Mark a task as completed."""

        return self.task_service.complete_task(task_id)

    def delete_task(self, task_id: str):
        """Delete a task."""

        return self.task_service.delete_task(task_id)

    # --------------------------------------------------
    # PRIORITIZATION
    # --------------------------------------------------

    def prioritize_tasks(self, today: date | None = None):
        """Rank all pending tasks by priority."""

        pending_tasks = self.task_service.get_pending_tasks()

        return self.priority_engine.prioritize_tasks(
            pending_tasks,
            today=today,
        )

    # --------------------------------------------------
    # TASK BREAKDOWN
    # --------------------------------------------------

    def add_subtask(self, parent_task_id: str, **subtask_data):
        """Add a subtask to an existing parent task."""

        return self.breakdown_engine.add_subtask(
            parent_task_id=parent_task_id,
            **subtask_data,
        )

    def get_task_breakdown(self, parent_task_id: str):
        """Retrieve a task and its subtasks with progress."""

        return self.breakdown_engine.get_breakdown(
            parent_task_id
        )

    # --------------------------------------------------
    # SCHEDULING
    # --------------------------------------------------

    def generate_schedule(
        self,
        start_time: datetime,
        available_minutes: int,
        today: date | None = None,
    ):
        """Generate a schedule from pending tasks."""

        tasks = self.task_service.get_pending_tasks()

        return self.scheduler.generate_schedule(
            tasks=tasks,
            start_time=start_time,
            available_minutes=available_minutes,
            today=today,
        )

    # --------------------------------------------------
    # DASHBOARD SUMMARY
    # --------------------------------------------------

    def get_dashboard_summary(self):
        """Return task statistics for the dashboard."""

        all_tasks = self.task_service.get_all_tasks()

        pending = [
            task for task in all_tasks
            if task.status == "pending"
        ]

        completed = [
            task for task in all_tasks
            if task.status == "completed"
        ]

        return {
            "total_tasks": len(all_tasks),
            "pending_tasks": len(pending),
            "completed_tasks": len(completed),
            "completion_percentage": round(
                len(completed) / len(all_tasks) * 100,
                2,
            ) if all_tasks else 0.0,
        }

    # --------------------------------------------------
    # LLM PRODUCTIVITY INSIGHTS
    # --------------------------------------------------

    def generate_productivity_insight(self):
        """
        Generate productivity recommendations using the
        configured LLM provider and its automatic fallback.
        """

        pending_tasks = self.task_service.get_pending_tasks()

        if not pending_tasks:
            return "You have no pending tasks. Great work!"

        task_data = [
            {
                "title": task.title,
                "description": task.description,
                "due_date": (
                    task.due_date.isoformat()
                    if task.due_date else None
                ),
                "estimated_minutes": task.estimated_minutes,
                "importance": task.importance,
                "urgency": task.urgency,
            }
            for task in pending_tasks
        ]

        prompt = (
            "Analyze the following pending tasks and provide "
            "practical productivity recommendations.\n\n"
            "Identify:\n"
            "1. The most important tasks to complete first.\n"
            "2. Tasks that may be urgent or overdue.\n"
            "3. A sensible order of work.\n"
            "4. Suggestions for managing the available time.\n\n"
            "Do not claim that any task has been completed or "
            "changed. Only provide recommendations.\n\n"
            f"Pending tasks:\n{json.dumps(task_data, indent=2)}"
        )

        system_prompt = (
            "You are an intelligent personal productivity "
            "assistant. Give clear, realistic, concise and "
            "actionable recommendations."
        )

        return self.llm_client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
        )