
import re

from src.llm.llm_client import LLMClient


class ReviewerAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def review(self, report):

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Research report cannot be empty.")

        prompt = f"""
You are an expert research report reviewer.

Review the following research report:

REPORT:
{report.strip()}

Evaluate the report based on:
1. Completeness and structure.
2. Clarity and readability.
3. Logical consistency.
4. Whether conclusions are supported by the presented findings.
5. Whether unsupported claims or fabricated citations are apparent.
6. Whether important sections are missing.

Important:
- You cannot independently verify facts or external sources.
- Do not claim that factual accuracy has been independently verified.
- Approve only if the report meets reasonable quality standards.
- If the report needs improvement, provide specific actionable feedback.

Return your response in EXACTLY this format:

APPROVED: YES

FEEDBACK:
The report is well-structured and meets the review criteria.

Use APPROVED: NO if revisions are required.
"""

        response = self.llm_client.generate(prompt)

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
            raise ValueError("Review feedback cannot be empty.")

        approved = approval_match.group(1).upper() == "YES"

        return {
            "review_feedback": feedback,
            "review_approved": approved
        }
