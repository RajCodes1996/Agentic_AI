import json
import re

from pydantic import ValidationError

from src.models.workflow_models import WorkflowPlan


class PlannerAgent:
    """Converts user goals into structured executable workflows."""

    SYSTEM_PROMPT = """
You are an expert autonomous workflow planning agent.

Your job is to convert the user's goal into a sequence of small,
clear, executable tasks.

Available tools:
1. calculator - Mathematical calculations.
2. file - Reading and writing files.
3. text - Text processing and formatting.

Rules:
- Create between 1 and 8 tasks.
- Assign exactly one available tool to each task.
- Tasks must be sequential and logically ordered.
- Keep descriptions clear and actionable.
- Include the required tool inputs in input_data.
- Do not invent tools.
- Return ONLY valid JSON.
- Do not include Markdown or explanations.

Required JSON format:
{
    "goal": "User's goal",
    "tasks": [
        {
            "task_id": 1,
            "description": "Task description",
            "tool_name": "text",
            "input_data": {}
        }
    ]
}
"""

    ALLOWED_TOOLS = {"calculator", "file", "text"}

    def __init__(self, llm_client, max_tasks=8):
        if max_tasks < 1 or max_tasks > 8:
            raise ValueError("max_tasks must be between 1 and 8.")

        self.llm_client = llm_client
        self.max_tasks = max_tasks

    def create_plan(self, goal):
        """Generate and validate a workflow plan."""

        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("Goal cannot be empty.")

        prompt = f"""
Create an executable workflow for this user goal:

{goal.strip()}

Return only the required JSON structure.
"""

        response = self.llm_client.generate(
            prompt=prompt,
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.1,
            max_tokens=1200,
        )

        try:
            data = self._parse_json(response)

            plan = WorkflowPlan.model_validate(data)

            if len(plan.tasks) > self.max_tasks:
                raise ValueError(
                    f"Plan exceeds the maximum of {self.max_tasks} tasks."
                )

            for task in plan.tasks:
                if task.tool_name not in self.ALLOWED_TOOLS:
                    raise ValueError(
                        f"Unsupported tool: {task.tool_name}"
                    )

            return plan

        except (json.JSONDecodeError, ValidationError) as exc:
            raise RuntimeError(
                "Planner returned an invalid workflow plan."
            ) from exc

    @staticmethod
    def _parse_json(response):
        """Extract JSON, including when the LLM adds Markdown fences."""

        if not isinstance(response, str) or not response.strip():
            raise ValueError("Planner response cannot be empty.")

        cleaned = response.strip()

        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )

        cleaned = re.sub(r"\s*```$", "", cleaned)

        start = cleaned.find("{")
        end = cleaned.rfind("}")

        if start == -1 or end == -1 or end < start:
            raise json.JSONDecodeError(
                "No JSON object found.",
                cleaned,
                0,
            )

        return json.loads(cleaned[start:end + 1])