
from src.llm.llm_client import LLMClient

class WriterAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def write(
        self,
        topic,
        research_findings,
        analysis,
        key_insights,
        review_feedback=None
    ):

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Research topic cannot be empty.")

        if not isinstance(research_findings, list) or not research_findings:
            raise ValueError(
                "Research findings must be a non-empty list."
            )

        for finding in research_findings:
            if not isinstance(finding, str) or not finding.strip():
                raise ValueError(
                    "Research findings cannot contain empty values."
                )

        if not isinstance(analysis, str) or not analysis.strip():
            raise ValueError("Analysis cannot be empty.")

        if not isinstance(key_insights, list) or not key_insights:
            raise ValueError(
                "Key insights must be a non-empty list."
            )

        for insight in key_insights:
            if not isinstance(insight, str) or not insight.strip():
                raise ValueError(
                    "Key insights cannot contain empty values."
                )

        findings_text = "\n\n".join(
            f"{index}. {finding.strip()}"
            for index, finding in enumerate(research_findings, start=1)
        )

        insights_text = "\n".join(
            f"- {insight.strip()}"
            for insight in key_insights
        )

        revision_instruction = ""

        if review_feedback and review_feedback.strip():
            revision_instruction = f"""
REVISION FEEDBACK:
{review_feedback.strip()}

Address this feedback while preserving supported findings.
Do not introduce unsupported information.
"""

        prompt = f"""
You are a concise professional research report writer.

TOPIC:
{topic.strip()}

RESEARCH FINDINGS:
{findings_text}

ANALYSIS:
{analysis.strip()}

KEY INSIGHTS:
{insights_text}

{revision_instruction}

Write a complete Markdown research report.

STRICT REQUIREMENTS:

- Target 220-260 words for the entire report.
- Include ALL seven sections listed below.
- Keep every section brief and informative.
- Use concise paragraphs and bullets.
- Never leave a section empty.
- Never end mid-sentence.
- Prioritize completing all seven sections over extra detail.
- Use only the supplied findings and analysis.
- Never invent statistics, citations, references, or facts.
- Clearly acknowledge missing evidence where relevant.
- Do not include commentary outside the report.

REQUIRED STRUCTURE:

# Research Report: {topic.strip()}

## Executive Summary
Maximum 35 words.

## Introduction
Maximum 30 words.

## Research Findings
Summarize the most important supplied findings in concise bullets.
Maximum 65 words.

## Detailed Analysis
Explain the main patterns and relationships.
Maximum 35 words.

## Key Insights
Present the most important insights in concise bullets.
Maximum 30 words.

## Limitations and Research Gaps
Mention genuine limitations and missing evidence.
Maximum 30 words.

## Conclusion
Provide a concise conclusion based on the supplied material.
Maximum 25 words.

IMPORTANT:
All seven headings are mandatory.
Complete the Conclusion before finishing the response.
Return only the complete Markdown report.
"""

        report = self.llm_client.generate(
            prompt,
            max_tokens=900
        )

        if not report or not report.strip():
            raise ValueError(
                "Writer agent received an empty response."
            )

        return report.strip()