from typing import Any

from pydantic import BaseModel, Field


class WorkflowTask(BaseModel):
    task_id: int = Field(gt=0)
    description: str = Field(min_length=3)
    tool_name: str = Field(min_length=1)
    input_data: dict[str, Any] = Field(default_factory=dict)


class WorkflowPlan(BaseModel):
    goal: str = Field(min_length=3)
    tasks: list[WorkflowTask] = Field(min_length=1, max_length=8)