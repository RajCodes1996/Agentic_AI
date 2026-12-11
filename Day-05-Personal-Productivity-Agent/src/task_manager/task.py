
from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import uuid4

@dataclass
class Task:
    title: str
    description: str = ""
    due_date: date | None = None
    estimated_minutes: int = 30
    id: str = field(default_factory=lambda: str(uuid4()))
    status: str = "pending"
    created_at: datetime = field(default_factory=datetime.now)