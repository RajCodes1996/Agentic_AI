
import pytest
from pydantic import ValidationError

from src.schemas.email_schemas import (
    EmailCategory,
    EmailUrgency,
    EmailSentiment,
    EmailSummaryOutput,
    EmailClassificationOutput,
    EmailExtractionOutput,
    EmailReplyOutput,
)


def test_valid_email_summary():
    result = EmailSummaryOutput(
        summary="Meeting scheduled for Monday.",
        key_points=["Meeting on Monday"],
        action_items=["Prepare presentation"]
    )

    assert result.summary == "Meeting scheduled for Monday."
    assert len(result.key_points) == 1


def test_empty_summary_rejected():
    with pytest.raises(ValidationError):
        EmailSummaryOutput(summary="")


def test_valid_email_classification():
    result = EmailClassificationOutput(
        category="finance",
        urgency="high",
        sentiment="negative",
        reason="The email reports a payment failure."
    )

    assert result.category == EmailCategory.FINANCE
    assert result.urgency == EmailUrgency.HIGH
    assert result.sentiment == EmailSentiment.NEGATIVE


def test_invalid_email_category_rejected():
    with pytest.raises(ValidationError):
        EmailClassificationOutput(
            category="unknown",
            urgency="high",
            sentiment="negative",
            reason="Invalid category test"
        )


def test_valid_email_extraction():
    result = EmailExtractionOutput(
        sender="john@example.com",
        recipients=["support@example.com"],
        mentioned_names=["John"],
        mentioned_dates=["Monday"],
        deadlines=["Friday"],
        action_items=["Send invoice"],
        key_details=["Payment pending"]
    )

    assert result.sender == "john@example.com"
    assert "Send invoice" in result.action_items


def test_email_extraction_optional_fields():
    result = EmailExtractionOutput()

    assert result.sender is None
    assert result.recipients == []
    assert result.action_items == []


def test_valid_email_reply():
    result = EmailReplyOutput(
        subject="Re: Meeting Schedule",
        greeting="Hello John,",
        body="Thank you for the update.",
        closing="Best regards,",
        tone="professional"
    )

    assert result.tone == "professional"


def test_empty_reply_body_rejected():
    with pytest.raises(ValidationError):
        EmailReplyOutput(
            subject="Re: Meeting",
            greeting="Hello,",
            body="",
            closing="Regards,",
            tone="professional"
        )
