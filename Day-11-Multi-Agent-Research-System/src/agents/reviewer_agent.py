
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

    def __init__(self, provider=None):
        # Review is performed locally using Python.
        # No LLM connection is required.
        self.provider = "python"

    def review(self, report):

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Research report cannot be empty.")

        report = report.strip()

        # Extract Markdown headings.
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

        # Extract content belonging to each required section.
        section_content = {}

        for index, section in enumerate(self.REQUIRED_SECTIONS):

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

        # Check for unfinished placeholders.
        placeholder_matches = self.PLACEHOLDER_PATTERN.findall(report)

        if placeholder_matches:

            return {
                "review_feedback": (
                    "The report contains unfinished placeholder text. "
                    "Please complete or remove it before approval."
                ),
                "review_approved": False
            }

        # Check for extremely short sections.
        short_sections = [
            section
            for section, content in section_content.items()
            if len(content.split()) < 5
        ]

        if short_sections:

            return {
                "review_feedback": (
                    "Some sections contain insufficient content: "
                    + ", ".join(short_sections)
                    + ". Please expand them."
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
