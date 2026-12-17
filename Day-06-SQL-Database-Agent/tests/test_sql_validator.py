
import pytest

from src.sql.sql_validator import SQLValidator


@pytest.fixture
def validator():
    return SQLValidator()


def test_valid_select_query(validator):
    query = "SELECT name, salary FROM employees"

    assert validator.validate(query) is True


def test_valid_select_with_where(validator):
    query = "SELECT * FROM employees WHERE salary > 80000"

    assert validator.validate(query) is True


def test_valid_select_with_join(validator):
    query = """
    SELECT employees.name, departments.name
    FROM employees
    JOIN departments
    ON employees.department_id = departments.id
    """

    assert validator.validate(query) is True


def test_reject_insert(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "INSERT INTO employees (name) VALUES ('Test')"
        )


def test_reject_update(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "UPDATE employees SET salary = 100000"
        )


def test_reject_delete(validator):
    with pytest.raises(ValueError):
        validator.validate("DELETE FROM employees")


def test_reject_drop(validator):
    with pytest.raises(ValueError):
        validator.validate("DROP TABLE employees")


def test_reject_multiple_statements(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "SELECT * FROM employees; DROP TABLE employees;"
        )


def test_reject_empty_query(validator):
    with pytest.raises(ValueError):
        validator.validate("")


def test_reject_invalid_sql(validator):
    with pytest.raises(ValueError):
        validator.validate("SELECT FROM WHERE")
