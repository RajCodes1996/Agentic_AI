
from unittest.mock import MagicMock

import pytest

from database.db_manager import DatabaseManager
from database.seed import seed_database
from src.sql.sql_generator import SQLGenerator


@pytest.fixture
def database(tmp_path):
    db_path = tmp_path / "generator_test.db"

    db = DatabaseManager(
        f"sqlite:///{db_path.as_posix()}"
    )

    seed_database(db)

    yield db

    db.dispose()


def test_generate_select_query(database):
    llm = MagicMock()

    llm.generate.return_value = (
        "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 5;"
    )

    generator = SQLGenerator(database, llm)

    result = generator.generate(
        "Show the top 5 highest-paid employees"
    )

    assert result.startswith("SELECT")
    assert "employees" in result
    assert "salary" in result

    llm.generate.assert_called_once()


def test_generate_rejects_empty_question(database):
    generator = SQLGenerator(database, MagicMock())

    with pytest.raises(ValueError):
        generator.generate("")


def test_clean_markdown_sql_response():
    response = """
    ```sql
    SELECT * FROM employees;
    ```
    """

    result = SQLGenerator._clean_response(response)

    assert result == "SELECT * FROM employees;"


def test_invalid_query_response():
    result = SQLGenerator._clean_response("INVALID_QUERY")

    assert result == "INVALID_QUERY"


def test_empty_llm_response_rejected():
    with pytest.raises(ValueError):
        SQLGenerator._clean_response(" ")