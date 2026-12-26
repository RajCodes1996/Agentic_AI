from src.llm.llm_client import LLMClient


class ResumeAnalyzer:

    def __init__(self, provider=None):
        self.llm_client = LLMClient(provider=provider)

    def analyze(self, resume_text, job_description=None):

        if not resume_text or not resume_text.strip():
            raise ValueError("Resume text cannot be empty.")

        job_description = (
            job_description.strip()
            if job_description
            else "No specific job description provided."
        )

        prompt = f"""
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

        return self.llm_client.generate(prompt)