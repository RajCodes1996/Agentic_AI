
from unittest.mock import Mock, patch

import pandas as pd

from src.agent.sql_agent import SQLAgent


def test_empty_question():
    agent = SQLAgent.__new__(SQLAgent)

    result = agent.run(" ")

    assert result["success"] is False
    assert result["error"] == "Question cannot be empty."


@patch("src.agent.sql_agent.SQLGenerator")
@patch("src.agent.sql_agent.QueryExecutor")
def test_successful_agent_workflow(mock_executor, mock_generator):
    agent = SQLAgent.__new__(SQLAgent)

    agent.generator = mock_generator.return_value
    agent.executor = mock_executor.return_value
    agent.formatter = Mock()

    agent.generator.generate.return_value = "SELECT * FROM employees"

    agent.executor.execute.return_value = {
        "success": True,
        "columns": ["name"],
        "rows": [{"name": "Aarav"}],
        "row_count": 1,
        "truncated": False,
        "error": None
    }

    agent.formatter.format_result.return_value = {
        "dataframe": pd.DataFrame([{"name": "Aarav"}]),
        "summary": "Query executed successfully. Retrieved 1 record(s)."
    }

    result = agent.run("Show all employees")

    assert result["success"] is True
    assert result["sql"] == "SELECT * FROM employees"
    assert len(result["dataframe"]) == 1


@patch("src.agent.sql_agent.SQLGenerator")
def test_invalid_generated_query(mock_generator):
    agent = SQLAgent.__new__(SQLAgent)
    agent.generator = mock_generator.return_value

    agent.generator.generate.return_value = "INVALID_QUERY"

    result = agent.run("Show unknown information")

    assert result["success"] is False
    assert result["error"] == "SQL generation failed."
