
import json
import pytest

from unittest.mock import Mock

from src.services.email_classifier import EmailClassifier
from src.schemas.email_schemas import (
    EmailCategory,
    EmailUrgency,
    EmailSentiment
)


@pytest.fixture
def llm_client():
    return Mock()


@pytest.fixture
def classifier(llm_client):
    return EmailClassifier(llm_client)


def test_successful_email_classification(classifier, llm_client):

    llm_client.generate.return_value = json.dumps({
        "category": "finance",
        "urgency": "high",
        "sentiment": "negative",
        "reason": "The email reports a payment failure."
    })

    result = classifier.classify(
        "My payment failed and I need assistance."
    )

    assert result.category == EmailCategory.FINANCE
    assert result.urgency == EmailUrgency.HIGH
    assert result.sentiment == EmailSentiment.NEGATIVE


def test_empty_email_rejected(classifier):

    with pytest.raises(ValueError):
        classifier.classify("")


def test_whitespace_email_rejected(classifier):

    with pytest.raises(ValueError):
        classifier.classify("   ")


def test_invalid_json_response(classifier, llm_client):

    llm_client.generate.return_value = "Invalid JSON"

    with pytest.raises(ValueError):
        classifier.classify("Please review my invoice.")


def test_invalid_category_rejected(classifier, llm_client):

    llm_client.generate.return_value = json.dumps({
        "category": "unknown",
        "urgency": "high",
        "sentiment": "negative",
        "reason": "Test classification."
    })

    with pytest.raises(ValueError):
        classifier.classify("Payment issue.")


def test_markdown_json_response(classifier, llm_client):

    llm_client.generate.return_value = """```json
{
    "category": "technical",
    "urgency": "critical",
    "sentiment": "negative",
    "reason": "The production server is down."
}
```"""

    result = classifier.classify("Our production server is down.")

    assert result.category == EmailCategory.TECHNICAL
    assert result.urgency == EmailUrgency.CRITICAL


def test_llm_failure_propagated(classifier, llm_client):

    llm_client.generate.side_effect = RuntimeError(
        "Gemini unavailable"
    )

    with pytest.raises(RuntimeError):
        classifier.classify("Please review this email.")
