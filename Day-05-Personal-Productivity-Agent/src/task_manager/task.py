
from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import uuid4


@dataclass
class Task:
    title: str
    description: str = ""
    due_date: date | None = None
    estimated_minutes: int = 30

    # Prioritization attributes
    importance: int = 3
    urgency: int = 3
    parent_task_id: str | None = None

    # System attributes
    id: str = field(default_factory=lambda: str(uuid4()))
    status: str = "pending"
    created_at: datetime = field(default_factory=datetime.now)
