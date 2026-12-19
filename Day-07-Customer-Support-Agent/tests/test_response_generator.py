
import pytest
from unittest.mock import Mock

from src.services.response_generator import ResponseGenerator


def test_generate_customer_response():
    llm = Mock()
    llm.generate.return_value = (
        "We apologize for the inconvenience. "
        "Our support team will investigate your payment issue."
    )

    generator = ResponseGenerator(llm)

    response = generator.generate(
        subject="Payment failed",
        description="My payment was deducted twice.",
        category="billing",
        sentiment="negative",
        priority="high"
    )

    assert "apologize" in response.lower()
    llm.generate.assert_called_once()


def test_empty_response_uses_fallback():
    llm = Mock()
    llm.generate.return_value = ""

    generator = ResponseGenerator(llm)

    response = generator.generate(
        "Login issue",
        "Unable to log in.",
        "account",
        "negative",
        "medium"
    )

    assert "Thank you for contacting" in response


def test_empty_subject():
    generator = ResponseGenerator(Mock())

    with pytest.raises(ValueError):
        generator.generate(
            "",
            "Payment failed.",
            "billing",
            "negative",
            "high"
        )


def test_empty_description():
    generator = ResponseGenerator(Mock())

    with pytest.raises(ValueError):
        generator.generate(
            "Payment issue",
            "",
            "billing",
            "negative",
            "high"
        )
