
import re


class AnalysisAgent:

    HEADING_PATTERN = re.compile(
        r"^(TASK\s*\d+|RESEARCH FINDING\s*\d+|"
        r"ANALYSIS|KEY INSIGHTS)\s*:?\s*$",
        re.IGNORECASE
    )

    LABEL_PATTERN = re.compile(
        r"^(Explanation|Concepts|Example|Challenge|"
        r"Limitation|Findings)\s*:\s*",
        re.IGNORECASE
    )

    def __init__(self, provider=None):
        self.provider = "python"

    @classmethod
    def _extract_statements(cls, research_findings):

        statements = []
        seen = set()

        for finding in research_findings:

            for line in finding.splitlines():

                line = line.strip()
                line = line.replace("**", "").replace("__", "")

                if not line:
                    continue

                line = re.sub(
                    r"^(?:\d+[\.\)]\s*|[-*•]\s*)",
                    "",
                    line
                ).strip()

                if cls.HEADING_PATTERN.match(line):
                    continue

                line = cls.LABEL_PATTERN.sub("", line).strip()

                if not line or line.endswith(":"):
                    continue

                sentences = re.split(
                    r"(?<=[.!?])\s+",
                    line
                )

                for sentence in sentences:

                    sentence = sentence.strip()

                    if not sentence:
                        continue

                    normalized = re.sub(
                        r"[^a-z0-9]+",
                        " ",
                        sentence.lower()
                    ).strip()

                    if normalized and normalized not in seen:
                        seen.add(normalized)

                        if sentence[-1] not in ".!?":
                            sentence += "."

                        statements.append(sentence)

        return statements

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

        statements = self._extract_statements(research_findings)

        if not statements:
            raise ValueError(
                "Research findings do not contain analyzable content."
            )

        analysis = " ".join(statements[:5])
        key_insights = statements[:3]

        return {
            "analysis": analysis,
            "key_insights": key_insights
        }
