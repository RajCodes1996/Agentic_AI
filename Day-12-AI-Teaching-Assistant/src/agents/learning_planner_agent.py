
from src.llm.llm_client import LLMClient


class LearningPlannerAgent:

    VALID_LEVELS = {
        "beginner",
        "intermediate",
        "advanced"
    }

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def create_plan(self, topic, level="beginner"):

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Topic cannot be empty.")

        if not isinstance(level, str):
            raise ValueError("Learning level must be a string.")

        level = level.strip().lower()

        if level not in self.VALID_LEVELS:
            raise ValueError(
                "Level must be beginner, intermediate, or advanced."
            )

        prompt = f"""
You are an expert educational curriculum designer.

Create a structured learning roadmap.

Topic: {topic.strip()}
Learner Level: {level}

Requirements:
1. Divide the topic into 5 to 7 learning modules.
2. Arrange modules in logical learning order.
3. Give each module a clear title.
4. Explain what the learner will understand in each module.
5. Include one practical activity per module.
6. Avoid assuming knowledge beyond the learner's level.

Format:

MODULE 1: [Title]
Learning Objective: [Objective]
Practical Activity: [Activity]

Continue for all modules.

Keep the roadmap clear and actionable.
"""

        response = self.llm_client.generate(
            prompt,
            max_tokens=700
        )

        if not isinstance(response, str) or not response.strip():
            raise ValueError(
                "Learning planner received an empty response."
            )

        return response.strip()
