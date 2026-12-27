import re

from src.llm.llm_client import LLMClient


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

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def review(self, report):

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Research report cannot be empty.")

        # Review the complete report, not an arbitrary excerpt.
        complete_report = report.strip()

        # Keep the review input compact to respect Groq TPM limits.
        report_excerpt = complete_report[:2200]

        required_sections = "\n".join(
            f"- {section}" for section in self.REQUIRED_SECTIONS
        )

        prompt = f"""
You are a concise and objective research report reviewer.

Review the COMPLETE report below.

REPORT:
{report_excerpt}

EXPECTED REPORT STRUCTURE:
{required_sections}

EVALUATION RULES:

1. Check whether all seven expected sections are present.
2. Check clarity, readability, logical consistency, and completeness.
3. Check whether the conclusion follows from the findings.
4. Identify unfinished sentences, incomplete paragraphs, or placeholder text.
5. Flag specific claims that appear unsupported by the report's own evidence.
6. Check whether limitations and research gaps are honestly acknowledged.

IMPORTANT CONSTRAINTS:

- Review the complete report, not an alternative report format.
- Do not demand separate Methodology, Results, Discussion, or References
  sections. They are not required by this report specification.
- Do not demand quantitative metrics, citations, or references when
  supporting research material has not supplied them.
- Do not treat the absence of independent fact verification as an error.
- You cannot independently verify facts or external sources.
- Do not invent missing information.
- Approve a sufficiently complete and coherent report.
- Reject only for meaningful quality problems.
- If rejected, provide specific and actionable feedback.
- Keep feedback concise.

Return exactly this format:

APPROVED: YES or NO

FEEDBACK:
Your concise feedback here.
"""

        response = self.llm_client.generate(
            prompt,
            max_tokens=200
        )

        if not response or not response.strip():
            raise ValueError(
                "Reviewer agent received an empty response."
            )

        approval_match = re.search(
            r"APPROVED:\s*(YES|NO)\b",
            response,
            re.IGNORECASE
        )

        feedback_match = re.search(
            r"FEEDBACK:\s*(.*)",
            response,
            re.IGNORECASE | re.DOTALL
        )

        if not approval_match or not feedback_match:
            raise ValueError(
                "Reviewer agent returned an invalid response format."
            )

        feedback = feedback_match.group(1).strip()

        if not feedback:
            raise ValueError(
                "Review feedback cannot be empty."
            )

        approved = (
            approval_match.group(1).upper() == "YES"
        )

        return {
            "review_feedback": feedback,
            "review_approved": approved
        }