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
REVIEWER FEEDBACK:
{review_feedback}

Revise the report carefully according to this feedback.
Address the identified weaknesses and preserve all supported findings.
Do not introduce unsupported facts or citations.
"""

        prompt = f"""
You are an expert research report writer.

Create a professional research report on the following topic:

TOPIC:
{topic.strip()}

RESEARCH FINDINGS:
{findings_text}

ANALYSIS:
{analysis.strip()}

KEY INSIGHTS:
{insights_text}
{revision_instruction}

Write a concise, professional Markdown research report.

STRICT OUTPUT REQUIREMENTS:
1. Keep the complete report between 350 and 400 words.
2. Include every requested section.
3. Use short paragraphs and concise bullet points.
4. Do not repeat information.
5. Never stop in the middle of a sentence.
6. Prioritize completing every section over providing lengthy explanations.
7. Do not invent statistics, citations, or references.
8. If evidence is unavailable, explicitly state that limitation.

Use these sections:

# Research Report: [Topic]

## Executive Summary
Summarize the most important findings.

## Introduction
Introduce the topic and explain its importance.

## Research Findings
Present the supplied research findings clearly.

## Detailed Analysis
Explain the analysis, patterns, and relationships.

## Key Insights
Present the most important insights.

## Limitations and Research Gaps
Discuss limitations and unanswered questions.
Do not invent limitations that are unsupported by the input.

## Conclusion
Provide a concise conclusion based on the supplied material.

Important instructions:
1. Use only the supplied research findings and analysis.
2. Do not invent statistics, citations, or sources.
3. Do not introduce unsupported facts.
4. Maintain a professional and objective tone.
5. Return the complete report in Markdown.
6. Do not include commentary outside the report.
"""

        report = self.llm_client.generate(
            prompt,
            max_tokens=900)

        if not report or not report.strip():
            raise ValueError(
                "Writer agent received an empty response."
            )

        return report.strip()