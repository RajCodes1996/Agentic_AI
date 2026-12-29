
from src.llm.llm_client import LLMClient


class TutorAgent:

    VALID_LEVELS = {
        "beginner",
        "intermediate",
        "advanced"
    }

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def explain(self, question, level="beginner"):

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not isinstance(level, str):
            raise ValueError("Learning level must be a string.")

        level = level.strip().lower()

        if level not in self.VALID_LEVELS:
            raise ValueError(
                "Level must be beginner, intermediate, or advanced."
            )

        level_instructions = {
            "beginner": (
                "Explain using simple language, everyday examples, "
                "and avoid unnecessary technical jargon."
            ),
            "intermediate": (
                "Explain the concept with technical details, "
                "practical examples, and relevant terminology."
            ),
            "advanced": (
                "Provide a technically rigorous explanation, "
                "including deeper mechanisms, assumptions, "
                "and relevant advanced concepts."
            )
        }

        prompt = f"""
You are an experienced and patient AI teaching assistant.

The learner asks:

{question.strip()}

Learner knowledge level: {level}

Instructions:
{level_instructions[level]}

Follow this structure:

1. Concept Overview
2. How It Works
3. Practical Example
4. Key Takeaways

Keep the explanation accurate, organized, and relevant.
Do not assume knowledge beyond the specified learner level.
"""

        response = self.llm_client.generate(
            prompt,
            max_tokens=500
        )

        if not isinstance(response, str) or not response.strip():
            raise ValueError(
                "Tutor agent received an empty response."
            )

        return response.strip()