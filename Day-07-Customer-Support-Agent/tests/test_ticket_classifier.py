
import json
import pytest
from unittest.mock import Mock

from src.services.ticket_classifier import TicketClassifier


def test_classify_billing_ticket():
    llm = Mock()
    llm.generate.return_value = '{"category": "billing"}'

    classifier = TicketClassifier(llm)

    result = classifier.classify(
        "Payment failed",
        "My payment was deducted twice."
    )

    assert result == "billing"


def test_classify_technical_ticket():
    llm = Mock()
    llm.generate.return_value = '{"category": "technical"}'

    classifier = TicketClassifier(llm)

    result = classifier.classify(
        "App crashing",
        "The application crashes when I log in."
    )

    assert result == "technical"


def test_invalid_llm_response_falls_back_to_general():
    llm = Mock()
    llm.generate.return_value = "I cannot classify this ticket."

    classifier = TicketClassifier(llm)

    result = classifier.classify(
        "Help needed",
        "I need assistance."
    )

    assert result == "general"


def test_invalid_category_falls_back_to_general():
    llm = Mock()
    llm.generate.return_value = json.dumps(
        {"category": "politics"}
    )

    classifier = TicketClassifier(llm)

    result = classifier.classify(
        "Question",
        "I need help."
    )

    assert result == "general"


def test_empty_subject():
    classifier = TicketClassifier(Mock())

    with pytest.raises(ValueError):
        classifier.classify("", "Payment problem")


def test_empty_description():
    classifier = TicketClassifier(Mock())

    with pytest.raises(ValueError):
        classifier.classify("Payment problem", "")