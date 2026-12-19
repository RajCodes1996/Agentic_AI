
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, Customer, Ticket


def setup_database():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    return Session()


def test_create_customer():
    session = setup_database()

    customer = Customer(
        name="Aarav Sharma",
        email="aarav@example.com"
    )

    session.add(customer)
    session.commit()

    assert customer.id is not None
    assert customer.name == "Aarav Sharma"

    session.close()


def test_create_ticket():
    session = setup_database()

    customer = Customer(
        name="Priya Verma",
        email="priya@example.com"
    )
    session.add(customer)
    session.commit()

    ticket = Ticket(
        customer_id=customer.id,
        subject="Payment failed",
        description="My payment was deducted but the order was not confirmed."
    )

    session.add(ticket)
    session.commit()

    assert ticket.id is not None
    assert ticket.priority == "medium"
    assert ticket.status == "open"
    assert ticket.customer.name == "Priya Verma"

    session.close()


def test_ticket_defaults():
    session = setup_database()

    customer = Customer(
        name="Rahul Mehta",
        email="rahul@example.com"
    )
    session.add(customer)
    session.commit()

    ticket = Ticket(
        customer_id=customer.id,
        subject="Login issue",
        description="Unable to log in."
    )
    session.add(ticket)
    session.commit()

    assert ticket.category == "unclassified"
    assert ticket.sentiment == "neutral"
    assert ticket.assigned_department == "unassigned"

    session.close()