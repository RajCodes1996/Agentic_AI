
import pytest

from database.db_manager import DatabaseManager
from database.models import Base
from src.services.ticket_service import TicketService


@pytest.fixture
def service():
    db = DatabaseManager("sqlite:///:memory:")
    db.create_tables()

    yield TicketService(db)

    db.dispose()


def test_create_ticket(service):
    ticket = service.create_ticket(
        customer_name="Aarav Sharma",
        customer_email="aarav@example.com",
        subject="Payment failed",
        description="My payment was deducted twice.",
        category="billing",
        sentiment="negative",
        priority="high"
    )

    assert ticket.id is not None
    assert ticket.category == "billing"
    assert ticket.assigned_department == "Finance"


def test_get_ticket(service):
    created = service.create_ticket(
        "Priya Verma",
        "priya@example.com",
        "Login issue",
        "Unable to log in.",
        category="account"
    )

    ticket = service.get_ticket(created.id)

    assert ticket is not None
    assert ticket.subject == "Login issue"


def test_get_all_tickets(service):
    service.create_ticket(
        "Aarav",
        "aarav@example.com",
        "Issue 1",
        "Description 1"
    )

    service.create_ticket(
        "Priya",
        "priya@example.com",
        "Issue 2",
        "Description 2"
    )

    assert len(service.get_all_tickets()) == 2


def test_update_ticket_status(service):
    ticket = service.create_ticket(
        "Rahul",
        "rahul@example.com",
        "Technical issue",
        "Application is crashing.",
        category="technical"
    )

    assert service.update_status(ticket.id, "resolved") is True
    assert service.get_ticket(ticket.id).status == "resolved"


def test_invalid_status(service):
    with pytest.raises(ValueError):
        service.update_status(1, "pending")


def test_invalid_category(service):
    with pytest.raises(ValueError):
        service.create_ticket(
            "Aarav",
            "aarav@example.com",
            "Question",
            "Need help.",
            category="unknown"
        )


def test_empty_customer_email(service):
    with pytest.raises(ValueError):
        service.create_ticket(
            "Aarav",
            "",
            "Question",
            "Need help."
        )


def test_missing_ticket(service):
    assert service.get_ticket(999) is None
    assert service.update_status(999, "resolved") is False
