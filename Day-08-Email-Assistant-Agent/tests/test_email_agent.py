import pytest
from unittest.mock import Mock

from src.agent.email_agent import EmailAgent, EmailAnalysisResult
from src.schemas.email_schemas import (
    EmailSummaryOutput,
    EmailClassificationOutput,
    EmailExtractionOutput,
    EmailReplyOutput,
    EmailCategory,
)


@pytest.fixture
def agent():
    agent = EmailAgent(Mock())

    agent.summarizer = Mock()
    agent.classifier = Mock()
    agent.extractor = Mock()
    agent.reply_generator = Mock()

    agent.summarizer.summarize.return_value = EmailSummaryOutput(
        summary="A report is requested."
    )

    agent.classifier.classify.return_value = EmailClassificationOutput(
        category="work",
        urgency="high",
        sentiment="neutral",
        reason="A report is requested."
    )

    agent.extractor.extract.return_value = EmailExtractionOutput(
        action_items=["Submit the report"]
    )

    agent.reply_generator.generate.return_value = EmailReplyOutput(
        subject="Re: Report",
        greeting="Hi Alex,",
        body="Thank you for your email.",
        closing="Best regards,",
        tone="professional"
    )

    return agent


def test_complete_email_analysis(agent):
    result = agent.analyze("Please submit the report.")

    assert isinstance(result, EmailAnalysisResult)
    assert result.summary.summary == "A report is requested."
    assert result.classification.category == EmailCategory.WORK
    assert result.extraction.action_items == ["Submit the report"]
    assert result.reply.subject == "Re: Report"


def test_empty_email_rejected(agent):
    with pytest.raises(ValueError):
        agent.analyze("")


def test_whitespace_email_rejected(agent):
    with pytest.raises(ValueError):
        agent.analyze("   ")


def test_all_services_receive_email(agent):
    email = "Please submit the report."

    agent.analyze(email)

    agent.summarizer.summarize.assert_called_once_with(email)
    agent.classifier.classify.assert_called_once_with(email)
    agent.extractor.extract.assert_called_once_with(email)
    agent.reply_generator.generate.assert_called_once_with(
        email, instructions=""
    )


def test_custom_reply_instructions(agent):
    agent.analyze(
        "Please submit the report.",
        instructions="Keep it short."
    )

    agent.reply_generator.generate.assert_called_once_with(
        "Please submit the report.",
        instructions="Keep it short."
    )


def test_service_failure_propagated(agent):
    agent.classifier.classify.side_effect = RuntimeError(
        "LLM unavailable"
    )

    with pytest.raises(RuntimeError):
        agent.analyze("Please submit the report.")