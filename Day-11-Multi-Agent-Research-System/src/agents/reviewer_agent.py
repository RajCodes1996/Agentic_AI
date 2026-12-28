
import re


class ReviewerAgent:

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
        r"\b(TODO|TBD|FIXME|Lorem ipsum)\b"
        r"|\[(?:insert|add|write|replace).*?\]",
        re.IGNORECASE
    )

    GENERIC_PATTERN = re.compile(
        r"^(TASK\s*\d+|RESEARCH FINDING\s*\d+|"
        r"Understanding the Basics of|"
        r"Current Applications of)\b",
        re.IGNORECASE
    )

    def __init__(self, provider=None):
        self.provider = "python"

    def review(self, report):

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Research report cannot be empty.")

        report = report.strip()

        headings = re.findall(
            r"^#{1,6}\s+(.+?)\s*$",
            report,
            re.MULTILINE
        )

        normalized_headings = [
            heading.strip().lower()
            for heading in headings
        ]

        missing_sections = [
            section
            for section in self.REQUIRED_SECTIONS
            if section.lower() not in normalized_headings
        ]

        if missing_sections:
            return {
                "review_feedback": (
                    "Missing required sections: "
                    + ", ".join(missing_sections)
                    + "."
                ),
                "review_approved": False
            }

        section_content = {}

        for section in self.REQUIRED_SECTIONS:

            heading_pattern = re.compile(
                rf"^#{{1,6}}\s+{re.escape(section)}\s*$",
                re.IGNORECASE | re.MULTILINE
            )

            match = heading_pattern.search(report)

            if not match:
                continue

            start = match.end()

            next_heading = re.search(
                r"^#{1,6}\s+.+$",
                report[start:],
                re.MULTILINE
            )

            end = (
                start + next_heading.start()
                if next_heading
                else len(report)
            )

            section_content[section] = report[start:end].strip()

        empty_sections = [
            section
            for section in self.REQUIRED_SECTIONS
            if not section_content.get(section)
        ]

        if empty_sections:
            return {
                "review_feedback": (
                    "The following sections contain no content: "
                    + ", ".join(empty_sections)
                    + "."
                ),
                "review_approved": False
            }

        if self.PLACEHOLDER_PATTERN.search(report):
            return {
                "review_feedback": (
                    "The report contains unfinished placeholder text."
                ),
                "review_approved": False
            }

        short_sections = [
            section
            for section, content in section_content.items()
            if len(content.split()) < 5
        ]

        if short_sections:
            return {
                "review_feedback": (
                    "Some sections contain insufficient content:"
                    + ", ".join(short_sections)
                    + ". Please expand them."
                ),
                "review_approved": False
            }

        # Detect generic headings accidentally included as findings.
        for section in [
            "Executive Summary",
            "Research Findings",
            "Detailed Analysis",
            "Key Insights",
            "Conclusion",
        ]:

            content = section_content[section]

            meaningful_lines = [
                line.strip("- ").strip()
                for line in content.splitlines()
                if line.strip()
            ]

            if any(
                self.GENERIC_PATTERN.match(line)
                for line in meaningful_lines
            ):
                return {
                    "review_feedback": (
                        f"The {section} section contains generic "
                        "research headings instead of meaningful "
                        "research content."
                    ),
                    "review_approved": False
                }

        # Detect reports containing excessive repetition.
        normalized_content = re.sub(
            r"[^a-z0-9]+",
            " ",
            report.lower()
        )

        words = normalized_content.split()

        if len(words) >= 20:

            unique_ratio = len(set(words)) / len(words)

            if unique_ratio < 0.30:
                return {
                    "review_feedback": (
                        "The report contains excessive repeated text. "
                        "Please improve the research content."
                    ),
                    "review_approved": False
                }

        return {
            "review_feedback": (
                "All seven required sections are present and contain "
                "content. No common unfinished placeholders were found. "
                "Structural review passed."
            ),
            "review_approved": True
        }
