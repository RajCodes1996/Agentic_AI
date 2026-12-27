
from src.llm.llm_client import LLMClient


class ResearchAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def research(self, research_plan):

        if not isinstance(research_plan, list) or not research_plan:
            raise ValueError("Research plan must be a non-empty list.")

        for task in research_plan:
            if not isinstance(task, str) or not task.strip():
                raise ValueError("Research tasks cannot be empty.")

        tasks_text = "\n".join(
            f"{index}. {task.strip()}"
            for index, task in enumerate(research_plan, start=1)
        )

        prompt = f"""
You are a concise AI research assistant.

Research the following tasks:
{tasks_text}

For each task:
1. Explain the main concepts.
2. Give one practical example.
3. Mention important limitations.

Use short, clear paragraphs.
Avoid repetition.
Do not invent statistics or citations.
You do not have live web access.

Return findings separately under TASK 1, TASK 2, etc.
"""

        response = self.llm_client.generate(prompt)

        if not response or not response.strip():
            raise ValueError(
                "Research agent received an empty response."
            )

        return [response.strip()]
