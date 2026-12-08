
import pandas as pd
import pytest

from src.analysis.query_interpreter import QueryInterpreter

@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Employee": ["Amit", "Rahul", "Priya", "Neha"],
        "Salary": [30000, 45000, 50000, 35000],
        "Department": ["IT", "HR", "IT", "Finance"],
        "Sales": [100, 200, 300, 150]
    })

def test_interpret_average_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Show the average salary",
        sample_dataframe
    )

    assert result["operation"] == "mean"
    assert result["column"] == "Salary"
    assert result["status"] == "success"

def test_interpret_median_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Calculate median sales",
        sample_dataframe
    )

    assert result["operation"] == "median"
    assert result["column"] == "Sales"

def test_interpret_total_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Calculate total sales",
        sample_dataframe
    )

    assert result["operation"] == "sum"
    assert result["column"] == "Sales"

def test_interpret_highest_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Find the highest salary",
        sample_dataframe
    )

    assert result["operation"] == "max"
    assert result["column"] == "Salary"

def test_interpret_lowest_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Find the lowest sales",
        sample_dataframe
    )

    assert result["operation"] == "min"
    assert result["column"] == "Sales"

def test_interpret_count_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Count employees",
        sample_dataframe
    )

    assert result["operation"] == "count"
    assert result["column"] == "Employee"

def test_interpret_top_n_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Show top 5 salary",
        sample_dataframe
    )

    assert result["operation"] == "top_n"
    assert result["limit"] == 5
    assert result["column"] == "Salary"

def test_interpret_group_count_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Show most employees by department",
        sample_dataframe
    )

    assert result["operation"] == "group_count"
    assert result["group_by"] == "Department"
    assert result["status"] == "success"

def test_unknown_column(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Show average revenue",
        sample_dataframe
    )

    assert result["status"] == "needs_clarification"

def test_non_numeric_column_for_mean(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Show average employee",
        sample_dataframe
    )

    assert result["status"] == "needs_clarification"

def test_unsupported_query(sample_dataframe):
    result = QueryInterpreter.interpret(
        "Tell me a joke",
        sample_dataframe
    )

    assert result["status"] == "unsupported"

def test_empty_query(sample_dataframe):
    with pytest.raises(ValueError):
        QueryInterpreter.interpret("", sample_dataframe)

def test_invalid_dataframe():
    with pytest.raises(TypeError):
        QueryInterpreter.interpret(
            "Show average salary",
            "invalid"
        )

def test_empty_dataframe():
    with pytest.raises(ValueError):
        QueryInterpreter.interpret(
            "Show average salary",
            pd.DataFrame()
        )