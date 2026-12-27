
import re

from src.llm.llm_client import LLMClient


class AnalysisAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def analyze(self, research_findings):

        if not isinstance(research_findings, list) or not research_findings:
            raise ValueError(
                "Research findings must be a non-empty list."
            )

        for finding in research_findings:
            if not isinstance(finding, str) or not finding.strip():
                raise ValueError(
                    "Research findings cannot contain empty values."
                )

        findings_text = "\n\n".join(
            f"{index}. {finding.strip()}"
            for index, finding in enumerate(research_findings, start=1)
        )

        prompt = f"""
You are an expert AI research analysis agent.

Analyze the following research findings:

{findings_text}

Your responsibilities:
1. Identify common patterns and relationships.
2. Extract the most important insights.
3. Identify contradictions or limitations.
4. Highlight research gaps and unanswered questions.
5. Provide evidence-based conclusions using only the supplied findings.
6. Do not invent facts, statistics, or sources.

Return your response using exactly this structure:

ANALYSIS:
Write a detailed analysis here.

KEY INSIGHTS:
1. First important insight.
2. Second important insight.
3. Third important insight.
"""

        response = self.llm_client.generate(prompt)

        if not response or not response.strip():
            raise ValueError(
                "Analysis agent received an empty response."
            )

        analysis_match = re.search(
            r"ANALYSIS:\s*(.*?)\s*KEY INSIGHTS:",
            response,
            re.IGNORECASE | re.DOTALL
        )

        insights_match = re.search(
            r"KEY INSIGHTS:\s*(.*)",
            response,
            re.IGNORECASE | re.DOTALL
        )

        if not analysis_match or not insights_match:
            raise ValueError(
                "Analysis agent returned an invalid response format."
            )

        analysis = analysis_match.group(1).strip()

        if not analysis:
            raise ValueError("Analysis section cannot be empty.")

        key_insights = []

        for line in insights_match.group(1).splitlines():

            line = line.strip()

            line = re.sub(
                r"^(?:\d+[\.\)]\s*|[-*•]\s*)",
                "",
                line
            ).strip()

            if line:
                key_insights.append(line)

        if not key_insights:
            raise ValueError(
                "Analysis agent did not generate any key insights."
            )

        return {
            "analysis": analysis,
            "key_insights": key_insights
        }
