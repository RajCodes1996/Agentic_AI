
import re

from src.llm.llm_client import LLMClient


class ReviewerAgent:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def review(self, report):

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Research report cannot be empty.")

        # Limit reviewer input to control token consumption.
        report_excerpt = report.strip()[:3000]

        prompt = f"""
You are a concise research report reviewer.

Review this report excerpt:

{report_excerpt}

Evaluate:
1. Completeness and required sections.
2. Clarity and readability.
3. Logical consistency.
4. Whether conclusions follow from findings.
5. Unsupported claims or fabricated citations.
6. Missing important sections.

Important:
- You cannot independently verify facts or sources.
- Do not claim independent factual verification.
- Approve only if the available report is sufficiently complete.
- Give concise, actionable feedback if rejected.

Return exactly:

APPROVED: YES or NO

FEEDBACK:
Your concise feedback here.
"""

        response = self.llm_client.generate(
            prompt,
            max_tokens=250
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
