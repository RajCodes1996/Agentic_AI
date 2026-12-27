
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
            for index, finding in enumerate(
                research_findings, start=1
            )
        )

        prompt = f"""
You are an expert AI research analysis agent.

Analyze these research findings:

{findings_text}

Responsibilities:
1. Identify common patterns and relationships.
2. Extract three important insights.
3. Identify contradictions and limitations.
4. Highlight research gaps.
5. Use only the supplied findings.
6. Never invent facts, statistics, or sources.

Keep the analysis concise (approximately 100-150 words).

Return exactly this format:

ANALYSIS:
Your analysis here.

KEY INSIGHTS:
1. First insight.
2. Second insight.
3. Third insight.

Do not add introductions or conclusions outside these sections.
"""

        response = self.llm_client.generate(prompt)

        if not isinstance(response, str) or not response.strip():
            raise ValueError(
                "Analysis agent received an empty response."
            )

        response = response.strip()

        # Remove optional Markdown heading formatting.
        normalized = re.sub(
            r"(?im)^\s*#{1,6}\s*",
            "",
            response
        )

        normalized = re.sub(
            r"\*\*(ANALYSIS|KEY INSIGHTS)\*\*",
            r"\1",
            normalized,
            flags=re.IGNORECASE
        )

        # Locate section headings, allowing minor variations.
        analysis_match = re.search(
            r"(?im)^\s*ANALYSIS\s*:\s*(.*?)(?=^\s*KEY\s+INSIGHTS\s*:|\Z)",
            normalized,
            re.DOTALL
        )

        insights_match = re.search(
            r"(?im)^\s*KEY\s+INSIGHTS\s*:?\s*(.*)\Z",
            normalized,
            re.DOTALL
        )

        if not analysis_match or not insights_match:
            raise ValueError(
                "Analysis agent returned an invalid response format."
            )

        analysis = analysis_match.group(1).strip()
        insights_text = insights_match.group(1).strip()

        if not analysis:
            raise ValueError(
                "Analysis section cannot be empty."
            )

        key_insights = []

        for line in insights_text.splitlines():

            line = line.strip()

            # Remove numbering and bullet characters.
            line = re.sub(
                r"^(?:\d+[\.\)]\s*|[-*•]\s*)",
                "",
                line
            ).strip()

            # Ignore empty lines and formatting-only lines.
            if line and line not in ["---", "***"]:
                key_insights.append(line)

        if not key_insights:
            raise ValueError(
                "Analysis agent did not generate any key insights."
            )

        return {
            "analysis": analysis,
            "key_insights": key_insights
        }
