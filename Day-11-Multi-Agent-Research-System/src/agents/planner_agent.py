
import re

from src.llm.llm_client import LLMClient


class PlannerAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def plan(self, topic):

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Research topic cannot be empty.")

        prompt = f"""
Create exactly 3 research tasks for this topic:

TOPIC: {topic.strip()}

Required coverage:
1. Background and fundamentals.
2. Applications and current developments.
3. Challenges and future opportunities.

STRICT FORMAT:
1. Short task description.
2. Short task description.
3. Short task description.

Rules:
- Each task must be one sentence.
- Maximum 15 words per task.
- Do not add objectives, explanations, or subheadings.
- Return only the three numbered lines.
"""

        response = self.llm_client.generate(
            prompt,
            max_tokens=220
        )

        if not isinstance(response, str) or not response.strip():
            raise ValueError("Planner returned an empty response.")

        tasks = []

        for line in response.splitlines():

            line = line.strip()

            # Remove Markdown formatting.
            line = line.replace("**", "").replace("__", "")

            # Accept numbered tasks or bullet-formatted tasks.
            match = re.match(
                r"^(?:(?:Task\s*)?\d+[\.\):]\s*|[-*•]\s*)(.+)$",
                line,
                re.IGNORECASE
            )

            if not match:
                continue

            task = match.group(1).strip()

            # Ignore explanatory labels.
            if re.match(
                r"^(objective|actionable steps|explanation|notes)\s*:",
                task,
                re.IGNORECASE
            ):
                continue

            if task:
                tasks.append(task)

        # Remove duplicate tasks while preserving order.
        unique_tasks = []

        for task in tasks:
            if task not in unique_tasks:
                unique_tasks.append(task)

        if len(unique_tasks) < 3:
            raise ValueError(
                f"Planner generated {len(unique_tasks)} valid tasks; "
                "exactly 3 are required."
            )

        return unique_tasks[:3]