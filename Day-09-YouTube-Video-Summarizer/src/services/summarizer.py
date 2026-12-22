
from src.llm.llm_client import LLMClient


class TranscriptSummarizer:

    SYSTEM_PROMPT = """
    You are an expert YouTube video summarizer.

    Your task is to analyze the provided transcript and produce
    a clear, informative, and well-structured summary.

    Follow this format:

    1. VIDEO OVERVIEW
       Provide a brief overview of the video.

    2. KEY POINTS
       List the most important points discussed.

    3. IMPORTANT TAKEAWAYS
       Highlight the main lessons or insights.

    4. CONCLUSION
       Summarize the overall message.

    Rules:
    - Use only information from the supplied transcript.
    - Do not invent facts or information.
    - Avoid unnecessary repetition.
    - Use clear and simple language.
    - Preserve important technical details.
    """

    def __init__(self, provider="ollama"):
        self.llm = LLMClient(provider=provider)

    def summarize(self, transcript):

        if not transcript or not transcript.strip():
            raise ValueError("Transcript cannot be empty.")

        prompt = f"""
        {self.SYSTEM_PROMPT}

        Summarize the following YouTube video transcript.

        TRANSCRIPT:
        {transcript}
        """

        return self.llm.generate(prompt)
