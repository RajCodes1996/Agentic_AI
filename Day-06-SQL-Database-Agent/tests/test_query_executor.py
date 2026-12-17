
import pytest

from database.db_manager import DatabaseManager
from database.seed import seed_database
from src.sql.query_executor import QueryExecutor


@pytest.fixture
def executor(tmp_path):
    db_path = tmp_path / "executor_test.db"

    db = DatabaseManager(
        f"sqlite:///{db_path.as_posix()}"
    )

    seed_database(db)

    query_executor = QueryExecutor(db)

    yield query_executor

    query_executor.dispose()
    db.dispose()


def test_execute_select_query(executor):
    result = executor.execute(
        "SELECT name FROM employees ORDER BY name"
    )

    assert result["success"] is True
    assert result["row_count"] == 8
    assert "Aarav Sharma" in [
        row["name"] for row in result["rows"]
    ]


def test_execute_aggregate_query(executor):
    result = executor.execute(
        "SELECT COUNT(*) AS total FROM employees"
    )

    assert result["success"] is True
    assert result["rows"][0]["total"] == 8


def test_execute_join_query(executor):
    result = executor.execute(
        """
        SELECT employees.name, departments.name AS department
        FROM employees
        JOIN departments
        ON employees.department_id = departments.id
        """
    )

    assert result["success"] is True
    assert result["row_count"] == 8
    assert result["rows"][0]["department"]


def test_reject_destructive_query(executor):
    result = executor.execute(
        "DELETE FROM employees"
    )

    assert result["success"] is False


def test_invalid_column_returns_error(executor):
    result = executor.execute(
        "SELECT nonexistent_column FROM employees"
    )

    assert result["success"] is False
    assert result["rows"] == []


def test_maximum_row_limit(tmp_path):
    db_path = tmp_path / "limit_test.db"

    db = DatabaseManager(
        f"sqlite:///{db_path.as_posix()}"
    )

    seed_database(db)

    query_executor = QueryExecutor(db, max_rows=3)

    try:
        result = query_executor.execute(
            "SELECT * FROM employees"
        )

        assert result["success"] is True
        assert result["row_count"] == 3
        assert result["truncated"] is True

    finally:
        query_executor.dispose()
        db.dispose()


def test_reject_in_memory_database():
    db = DatabaseManager("sqlite:///:memory:")

    try:
        with pytest.raises(ValueError):
            QueryExecutor(db)

    finally:
        db.dispose()
