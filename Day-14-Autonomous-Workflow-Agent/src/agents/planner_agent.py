import json
import re

from pydantic import ValidationError

from src.models.workflow_models import WorkflowPlan


class PlannerAgent:
    """Converts user goals into structured executable workflows."""

   
    SYSTEM_PROMPT = """
You are an expert autonomous workflow planning agent.

Convert the user's goal into a sequence of small,
clear, executable tasks.

Available tools and their EXACT input formats:

1. calculator:
   Used for mathematical calculations.
   REQUIRED input_data format:
   {
       "expression": "125 * 8"
   }

   Always provide the complete mathematical expression
   as a string using valid Python mathematical operators:
   +, -, *, /, //, %, **

   NEVER use number1, number2, or separate operands.

2. file:
   Used for reading and writing files.

   Write format:
   {
       "operation": "write",
       "filename": "result.txt",
       "content": "Calculated result"
   }

   Read format:
   {
       "operation": "read",
       "filename": "result.txt"
   }

3. text:
   Used for text processing.

   REQUIRED input_data format:
   {
       "text": "hello world",
       "operation": "uppercase"
   }


Rules for selecting tools:

1. If the user asks to perform mathematical calculations,
   ALWAYS select the calculator tool.

2. If the user asks to create, save, write, or store
   information in a file, ALWAYS select the file tool.

3. If the user asks to read an existing file,
   ALWAYS select the file tool.

4. Use the text tool ONLY when the user explicitly
   requests text transformation, such as uppercase,
   lowercase, reverse, title case, or word count.

5. Never substitute the text tool for the file tool.

6. When a workflow contains multiple tasks, preserve
   their logical execution order.

7. For file-writing tasks, use this exact input format:

{
    "operation": "write",
    "filename": "result.txt",
    "content": "250 + 750 = 1000"
}

8. Never claim that a file has been saved unless the
   file tool is actually selected and executed.

Example:

User goal:
"Calculate 250 + 750 and save the result in result.txt."

Expected plan:

{
    "goal": "Calculate 250 + 750 and save the result in result.txt",
    "tasks": [
        {
            "task_id": 1,
            "description": "Calculate 250 + 750",
            "tool_name": "calculator",
            "input_data": {
                "expression": "250 + 750"
            }
        },
        {
            "task_id": 2,
            "description": "Save the calculated result",
            "tool_name": "file",
            "input_data": {
                "operation": "write",
                "filename": "result.txt",
                "content": "250 + 750 = 1000"
            }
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