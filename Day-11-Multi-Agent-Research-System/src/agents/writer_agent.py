
import re


class WriterAgent:

    REQUIRED_SECTIONS = [
        "Executive Summary",
        "Introduction",
        "Research Findings",
        "Detailed Analysis",
        "Key Insights",
        "Limitations and Research Gaps",
        "Conclusion",
    ]

    PLACEHOLDER_PATTERN = re.compile(
        r"\b(TODO|TBD|FIXME|Lorem ipsum)\b",
        re.IGNORECASE
    )

    def __init__(self, provider=None):
        self.provider = "python"

    @staticmethod
    def _clean_lines(text):

        lines = []
        seen = set()

        for line in text.splitlines():

            line = line.strip()
            line = line.replace("**", "").replace("__", "")

            if not line:
                continue

            line = re.sub(
                r"^(?:\d+[\.\)]\s*|[-*•]\s*)",
                "",
                line
            ).strip()

            if re.match(
                r"^(TASK\s*\d+|RESEARCH FINDING\s*\d+|"
                r"ANALYSIS|KEY INSIGHTS)\s*:?\s*$",
                line,
                re.IGNORECASE
            ):
                continue

            line = re.sub(
                r"^(Explanation|Concepts|Example|Challenge|"
                r"Limitation|Findings)\s*:\s*",
                "",
                line,
                flags=re.IGNORECASE
            ).strip()

            if not line or line.endswith(":"):
                continue

            sentences = re.split(
                r"(?<=[.!?])\s+",
                line
            )

            for sentence in sentences:

                sentence = sentence.strip()

                if len(sentence.split()) < 5:
                    continue

                if sentence[-1] not in ".!?":
                    sentence += "."

                normalized = re.sub(
                    r"[^a-z0-9]+",
                    " ",
                    sentence.lower()
                ).strip()

                if normalized and normalized not in seen:
                    seen.add(normalized)
                    lines.append(sentence)

        return lines

    @staticmethod
    def _extract_limitations(research_findings):

        limitations = []
        seen = set()

        for finding in research_findings:

            current_label = None

            for line in finding.splitlines():

                line = line.strip()

                if not line:
                    continue

                label_match = re.match(
                    r"^(Explanation|Concepts|Example|Challenge|"
                    r"Limitation|Findings)\s*:\s*(.*)$",
                    line,
                    re.IGNORECASE
                )

                if label_match:

                    current_label = label_match.group(1).lower()
                    content = label_match.group(2).strip()

                else:
                    content = line

                if current_label not in ("challenge", "limitation"):
                    continue

                if not content:
                    continue

                cleaned = WriterAgent._clean_lines(content)

                for sentence in cleaned:

                    normalized = re.sub(
                        r"[^a-z0-9]+",
                        " ",
                        sentence.lower()
                    ).strip()

                    if normalized and normalized not in seen:
                        seen.add(normalized)
                        limitations.append(sentence)

        return limitations

    @staticmethod
    def _select_sentences(sentences, maximum=3):
        return sentences[:maximum]

    @staticmethod
    def _capitalize_first(text):

        if not text:
            return text

        return text[0].upper() + text[1:]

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

        if review_feedback is not None and not isinstance(
            review_feedback, str
        ):
            raise ValueError("Review feedback must be a string.")

        findings = self._clean_lines(
            "\n".join(research_findings)
        )

        insights = self._clean_lines(
            "\n".join(key_insights)
        )

        analysis_sentences = self._clean_lines(analysis)

        if not findings:
            raise ValueError(
                "Research findings do not contain usable content."
            )

        if not insights:
            insights = findings[:3]

        if not analysis_sentences:
            analysis_sentences = findings[:3]

        executive_summary = " ".join(
            self._select_sentences(findings, 2)
        )

        introduction = (
            f"This report examines {topic.strip()}. "
            "It summarizes the research findings and analysis "
            "provided by the research workflow."
        )

        findings_section = "\n".join(
            f"- {item}"
            for item in self._select_sentences(findings, 5)
        )

        detailed_analysis = " ".join(
            self._select_sentences(analysis_sentences, 5)
        )

        insights_section = "\n".join(
            f"- {item}"
            for item in self._select_sentences(insights, 3)
        )

        limitation_items = self._extract_limitations(
            research_findings
        )

        if limitation_items:

            limitations = "\n".join(
                f"- {item}"
                for item in self._select_sentences(
                    limitation_items,
                    3
                )
            )

        else:

            limitations = (
                "The supplied research findings do not explicitly "
                "identify specific challenges or limitations. "
                "Further evidence is needed to evaluate these areas."
            )

        conclusion_sentence = self._capitalize_first(insights[0])

        conclusion = (
            "Overall, the supplied findings indicate that "
            + conclusion_sentence[0].lower()
            + conclusion_sentence[1:]
        )

        report = f"""# Research Report: {topic.strip()}

## Executive Summary
{executive_summary}

## Introduction
{introduction}

## Research Findings
{findings_section}

## Detailed Analysis
{detailed_analysis}

## Key Insights
{insights_section}

## Limitations and Research Gaps
{limitations}

## Conclusion
{conclusion}
"""

        return report.strip()
