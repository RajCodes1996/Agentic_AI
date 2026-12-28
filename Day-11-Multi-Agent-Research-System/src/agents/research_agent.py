
from src.llm.llm_client import LLMClient


class ResearchAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def research(self, research_plan):

        if not isinstance(research_plan, list) or not research_plan:
            raise ValueError(
                "Research plan must be a non-empty list."
            )

        for task in research_plan:
            if not isinstance(task, str) or not task.strip():
                raise ValueError(
                    "Research tasks cannot be empty."
                )

        tasks_text = "\n".join(
            f"- {task.strip()}"
            for task in research_plan[:3]
        )

        prompt = f"""
You are a knowledgeable healthcare AI research assistant.

Research the following topics:

{tasks_text}

IMPORTANT:
Do not repeat the topic as an answer.
Do not write headings without explanations.
Write complete factual sentences.

For EACH topic, provide:
1. Explanation: Explain the topic in 2 useful sentences.
2. Example: Give one realistic healthcare example.
3. Challenge: Explain one practical limitation.

Use this exact structure:

RESEARCH FINDING 1:
Explanation: [Your explanation]
Example: [Your example]
Challenge: [Your challenge]

RESEARCH FINDING 2:
Explanation: [Your explanation]
Example: [Your example]
Challenge: [Your challenge]

RESEARCH FINDING 3:
Explanation: [Your explanation]
Example: [Your example]
Challenge: [Your challenge]

Use simple language.
Avoid repeating the same information.
Do not invent statistics or citations.
"""

        response = self.llm_client.generate(
            prompt,
            max_tokens=700
        )

        if not isinstance(response, str) or not response.strip():
            raise ValueError(
                "Research agent received an empty response."
            )

        return [response.strip()]
