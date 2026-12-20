
import json
import pytest
from unittest.mock import Mock

from src.services.email_summarizer import EmailSummarizer


@pytest.fixture
def llm_client():
    return Mock()


@pytest.fixture
def summarizer(llm_client):
    return EmailSummarizer(llm_client)


def test_successful_email_summarization(summarizer, llm_client):

    llm_client.generate.return_value = json.dumps({
        "summary": "Project meeting scheduled for Monday.",
        "key_points": [
            "Meeting at 10 AM",
            "Budget update required"
        ],
        "action_items": [
            "Prepare project report",
            "Share updated budget"
        ]
    })

    result = summarizer.summarize(
        "Please attend the project meeting on Monday at 10 AM."
    )

    assert result.summary == "Project meeting scheduled for Monday."
    assert len(result.key_points) == 2
    assert len(result.action_items) == 2


def test_empty_email_rejected(summarizer):

    with pytest.raises(ValueError):
        summarizer.summarize("")


def test_whitespace_email_rejected(summarizer):

    with pytest.raises(ValueError):
        summarizer.summarize("   ")


def test_invalid_json_response(summarizer, llm_client):

    llm_client.generate.return_value = "Invalid JSON"

    with pytest.raises(ValueError):
        summarizer.summarize("Meeting scheduled for Monday.")


def test_empty_summary_rejected(summarizer, llm_client):

    llm_client.generate.return_value = json.dumps({
        "summary": "",
        "key_points": [],
        "action_items": []
    })

    with pytest.raises(ValueError):
        summarizer.summarize("Project meeting scheduled.")


def test_markdown_json_response(summarizer, llm_client):

    llm_client.generate.return_value = """```json
{
    "summary": "Invoice payment is pending.",
    "key_points": ["Invoice pending"],
    "action_items": ["Complete payment"]
}
```"""

    result = summarizer.summarize("Please complete the invoice payment.")

    assert result.summary == "Invoice payment is pending."


def test_llm_failure_propagated(summarizer, llm_client):

    llm_client.generate.side_effect = RuntimeError(
        "Gemini unavailable"
    )

    with pytest.raises(RuntimeError):
        summarizer.summarize("Please review this email.")
