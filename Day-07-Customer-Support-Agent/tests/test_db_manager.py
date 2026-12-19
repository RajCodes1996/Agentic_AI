
import pytest

from database.db_manager import DatabaseManager
from database.models import Customer


def test_database_initialization():
    db = DatabaseManager("sqlite:///:memory:")
    db.create_tables()

    assert db.engine is not None

    db.dispose()


def test_database_session():
    db = DatabaseManager("sqlite:///:memory:")
    db.create_tables()

    with db.get_session() as session:
        customer = Customer(
            name="Aarav Sharma",
            email="aarav@example.com"
        )
        session.add(customer)

    with db.get_session() as session:
        saved = session.query(Customer).filter_by(
            email="aarav@example.com"
        ).first()

        assert saved is not None
        assert saved.name == "Aarav Sharma"

    db.dispose()


def test_database_empty_url():
    with pytest.raises(ValueError):
        DatabaseManager("")


def test_session_rollback():
    db = DatabaseManager("sqlite:///:memory:")
    db.create_tables()

    with pytest.raises(RuntimeError):
        with db.get_session() as session:
            session.add(
                Customer(
                    name="Test Customer",
                    email="test@example.com"
                )
            )
            raise RuntimeError("Simulated failure")

    with db.get_session() as session:
        saved = session.query(Customer).filter_by(
            email="test@example.com"
        ).first()

        assert saved is None

    db.dispose()
