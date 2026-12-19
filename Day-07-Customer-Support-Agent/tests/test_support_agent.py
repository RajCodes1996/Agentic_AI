
import pytest
from unittest.mock import Mock

from database.db_manager import DatabaseManager
from src.agent.support_agent import SupportAgent


@pytest.fixture
def setup_agent():
    db = DatabaseManager("sqlite:///:memory:")
    db.create_tables()

    llm = Mock()

    llm.generate.side_effect = [
        '{"category": "billing"}',
        '{"sentiment": "negative", "priority": "high"}',
        "We apologize for the inconvenience. Our team will investigate."
    ]

    agent = SupportAgent(db, llm)

    yield agent, db

    db.dispose()


def test_process_ticket_successfully(setup_agent):
    agent, _ = setup_agent

    result = agent.process_ticket(
        customer_name="Aarav Sharma",
        customer_email="aarav@example.com",
        subject="Payment failed",
        description="My payment was deducted twice."
    )

    assert result["success"] is True
    assert result["ticket_id"] is not None
    assert result["category"] == "billing"
    assert result["sentiment"] == "negative"
    assert result["priority"] == "high"
    assert result["department"] == "Finance"
    assert result["status"] == "open"


def test_process_ticket_empty_subject(setup_agent):
    agent, _ = setup_agent

    with pytest.raises(ValueError):
        agent.process_ticket(
            "Aarav",
            "aarav@example.com",
            "",
            "Payment issue"
        )


def test_process_ticket_empty_description(setup_agent):
    agent, _ = setup_agent

    with pytest.raises(ValueError):
        agent.process_ticket(
            "Aarav",
            "aarav@example.com",
            "Payment issue",
            ""
        )


def test_process_ticket_llm_failure(setup_agent):
    agent, _ = setup_agent
    agent.classifier.llm_client.generate.side_effect = RuntimeError(
        "LLM unavailable"
    )

    result = agent.process_ticket(
        "Aarav",
        "aarav@example.com",
        "Payment issue",
        "Payment failed."
    )

    assert result["success"] is False
    assert result["ticket_id"] is None
    assert result["error"] == "Ticket processing failed. Please try again."
