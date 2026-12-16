
from sqlalchemy import text

from database.db_manager import DatabaseManager


def test_database_connection(tmp_path):
    db_path = tmp_path / "test.db"
    database_url = f"sqlite:///{db_path.as_posix()}"

    db = DatabaseManager(database_url)

    try:
        with db.get_session() as session:
            result = session.execute(
                text("SELECT 1")
            ).scalar_one()

        assert result == 1
        assert db_path.exists()

    finally:
        db.dispose()


def test_database_manager_rejects_empty_url():
    import pytest

    with pytest.raises(ValueError):
        DatabaseManager("")


def test_database_session_rolls_back_on_error(tmp_path):
    import pytest

    db_path = tmp_path / "rollback.db"
    database_url = f"sqlite:///{db_path.as_posix()}"

    db = DatabaseManager(database_url)

    try:
        with pytest.raises(RuntimeError):
            with db.get_session() as session:
                session.execute(text("SELECT 1"))
                raise RuntimeError("Simulated failure")

    finally:
        db.dispose()
