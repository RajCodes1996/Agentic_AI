from pydantic import BaseModel

from src.schemas.email_schemas import (
    EmailSummaryOutput,
    EmailClassificationOutput,
    EmailExtractionOutput,
    EmailReplyOutput,
)
from src.services.email_summarizer import EmailSummarizer
from src.services.email_classifier import EmailClassifier
from src.services.email_extractor import EmailExtractor
from src.services.email_reply_generator import EmailReplyGenerator


class EmailAnalysisResult(BaseModel):
    summary: EmailSummaryOutput
    classification: EmailClassificationOutput
    extraction: EmailExtractionOutput
    reply: EmailReplyOutput


class EmailAgent:
    def __init__(self, llm_client):
        self.summarizer = EmailSummarizer(llm_client)
        self.classifier = EmailClassifier(llm_client)
        self.extractor = EmailExtractor(llm_client)
        self.reply_generator = EmailReplyGenerator(llm_client)

    def analyze(
        self,
        email_text: str,
        instructions: str = ""
    ) -> EmailAnalysisResult:

        if not email_text or not email_text.strip():
            raise ValueError("Email content cannot be empty.")

        summary = self.summarizer.summarize(email_text)

        classification = self.classifier.classify(email_text)

        extraction = self.extractor.extract(email_text)

        reply = self.reply_generator.generate(
            email_text,
            instructions=instructions
        )

        return EmailAnalysisResult(
            summary=summary,
            classification=classification,
            extraction=extraction,
            reply=reply,
        )