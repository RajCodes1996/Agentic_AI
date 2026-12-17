
import pandas as pd

from src.utils.result_formatter import ResultFormatter


def test_convert_result_to_dataframe():
    result = {
        "success": True,
        "columns": ["name", "salary"],
        "rows": [
            {"name": "Aarav", "salary": 50000},
            {"name": "Priya", "salary": 60000}
        ],
        "row_count": 2,
        "truncated": False,
        "error": None
    }

    formatter = ResultFormatter()
    dataframe = formatter.to_dataframe(result)

    assert isinstance(dataframe, pd.DataFrame)
    assert len(dataframe) == 2
    assert list(dataframe.columns) == ["name", "salary"]


def test_empty_result():
    result = {
        "success": True,
        "columns": ["name"],
        "rows": [],
        "row_count": 0,
        "truncated": False,
        "error": None
    }

    formatter = ResultFormatter()

    assert formatter.to_dataframe(result).empty
    assert "No records found" in formatter.format_summary(result)


def test_failed_query():
    result = {
        "success": False,
        "error": "Invalid SQL query"
    }

    formatter = ResultFormatter()

    assert formatter.to_dataframe(result).empty
    assert "Invalid SQL query" in formatter.format_summary(result)


def test_truncated_result():
    result = {
        "success": True,
        "columns": ["name"],
        "rows": [{"name": "Aarav"}],
        "row_count": 1,
        "truncated": True,
        "error": None
    }

    formatter = ResultFormatter()

    assert "truncated" in formatter.format_summary(result).lower()


def test_format_complete_result():
    result = {
        "success": True,
        "columns": ["name"],
        "rows": [{"name": "Aarav"}],
        "row_count": 1,
        "truncated": False,
        "error": None
    }

    formatted = ResultFormatter().format_result(result)

    assert isinstance(formatted["dataframe"], pd.DataFrame)
    assert "Retrieved 1 record" in formatted["summary"]
