import re
import threading

from src.llm.llm_client import LLMClient


class ResumeAnalyzer:

    # Input limits for local models (characters)
    LOCAL_RESUME_LIMIT = 2500
    LOCAL_JD_LIMIT = 600

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

        # Load the local model in the background
        threading.Thread(
            target=self.llm_client.warm_up, daemon=True
        ).start()

    def analyze(self, resume_text, job_description=None):

        return self.llm_client.generate(
            self._build_prompt(resume_text, job_description)
        )

    def analyze_stream(self, resume_text, job_description=None):

        return self.llm_client.generate_stream(
            self._build_prompt(resume_text, job_description)
        )

    @staticmethod
    def _compact(text, limit):

        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\s*\n\s*", "\n", text)
        return text.strip()[:limit]

    def _build_prompt(self, resume_text, job_description):

        if not resume_text or not resume_text.strip():
            raise ValueError("Resume text cannot be empty.")

        job_description = (
            job_description.strip()
            if job_description
            else "No specific job description provided."
        )

        if self.llm_client.provider == "ollama":
            resume = self._compact(resume_text, self.LOCAL_RESUME_LIMIT)
            jd = self._compact(job_description, self.LOCAL_JD_LIMIT)

            return f"""You are a resume analyst. Use only facts from the resume.

RESUME:
{resume}

JOB DESCRIPTION:
{jd}

Reply with these headings, 1 short bullet each, under 120 words total:
Summary
Strengths
Skill Gaps
Experience and Education
Improvements
Job Suitability
"""

        return f"""
You are an expert professional resume analyst.

Analyze the following resume carefully.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Provide your analysis using these sections:

1. RESUME SUMMARY
2. KEY STRENGTHS
3. MISSING OR WEAK SKILLS
4. EXPERIENCE ANALYSIS
5. EDUCATION ANALYSIS
6. WEAKNESSES
7. IMPROVEMENT RECOMMENDATIONS
8. JOB SUITABILITY

Instructions:
- Base your analysis on the supplied resume.
- Do not invent qualifications or experience.
- Clearly distinguish missing information from actual weaknesses.
- If no job description is supplied, provide a general resume assessment.
- Give practical and actionable recommendations.
"""
