
import re

from src.llm.llm_client import LLMClient


class PlannerAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def plan(self, topic):

        if not topic or not topic.strip():
            raise ValueError("Research topic cannot be empty.")

        prompt = f"""
You are an expert research planning agent.

Your task is to create a structured research plan.

RESEARCH TOPIC:
{topic.strip()}

Instructions:
1. Break the topic into 5 to 7 meaningful research tasks.
2. Each task must focus on a distinct aspect.
3. Tasks must be specific and actionable.
4. Cover background, current developments, applications,
   challenges, and future opportunities where relevant.
5. Return only the numbered research tasks.
6. Do not include an introduction or conclusion.

Example format:
1. Research the background and fundamentals.
2. Identify major applications.
3. Investigate current developments.
4. Analyze challenges and limitations.
5. Explore future opportunities.
"""

        response = self.llm_client.generate(prompt)

        if not response or not response.strip():
            raise ValueError("Planner returned an empty response.")

        tasks = []

        for line in response.splitlines():

            line = line.strip()

            # Remove numbering and bullet formatting.
            line = re.sub(
                r"^(?:\d+[\.\)]\s*|[-*•]\s*)",
                "",
                line
            ).strip()

            if line:
                tasks.append(line)

        if not tasks:
            raise ValueError("Planner could not generate research tasks.")

        return tasks
