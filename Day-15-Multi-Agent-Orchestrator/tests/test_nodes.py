import pandas as pd
import pytest

from src.graph.nodes import (
    aggregator_node,
    data_analyst_node,
    insight_node,
    planner_node,
    reviewer_node,
    writer_node,
)


class FakeLLM:
    def __init__(self, response):
        self.response = response

    def generate(self, **kwargs):
        return self.response


@pytest.fixture
def sample_state():
    return {
        "goal": "Analyze sales performance and recommend improvements.",
        "dataframe": pd.DataFrame({
            "Product": ["A", "B", "A", "C"],
            "Sales": [100, 200, 150, 300],
            "Region": ["North", "South", "North", "West"],
        }),
        "errors": [],
    }


def test_planner_node(sample_state):
    result = planner_node(sample_state)

    assert result["plan"]["objective"] == sample_state["goal"]
    assert result["plan"]["steps"]


def test_data_analyst_node(sample_state):
    result = data_analyst_node(sample_state)

    summary = result["dataset_summary"]

    assert summary["rows"] == 4
    assert summary["columns_count"] == 3
    assert summary["duplicate_rows"] == 0
    assert summary["numeric_summary"]["Sales"]["mean"] == 187.5

    product_sales = summary["grouped_numeric_summary"]["Product"]["Sales"]

    assert product_sales["A"]["sum"] == 250.0
    assert product_sales["B"]["sum"] == 200.0
    assert product_sales["C"]["sum"] == 300.0


def test_data_analyst_missing_dataframe():
    result = data_analyst_node({"errors": []})

    assert "errors" in result
    assert "DataFrame is required" in result["errors"][0]


def test_insight_node(sample_state):
    sample_state.update(data_analyst_node(sample_state))
    result = insight_node(sample_state)

    assert "C has the highest total Sales (300)" in result["insights"]["key_findings"][0]
    assert result["insights"]["recommendations"]


def test_writer_node(sample_state):
    result = writer_node(sample_state, FakeLLM("Sales vary."))

    assert "Executive Summary" in result["report"]
    assert "Sales vary." in result["report"]


def test_reviewer_node(sample_state):
    sample_state["executive_summary"] = "Sales vary."
    result = reviewer_node(sample_state)

    assert result["review_approved"] is True
    assert result["review_attempts"] == 1
    assert "report" not in result


def test_reviewer_replaces_invented_numbers(sample_state):
    sample_state["executive_summary"] = "Sales hit 999,999."
    sample_state["insights"] = {"key_findings": ["C leads with 300."]}
    result = reviewer_node(sample_state)

    assert "999,999" not in result["report"]
    assert "C leads with 300." in result["report"]


def test_aggregator_node():
    state = {
        "report": "# Final Report\nSales increased.",
        "review_approved": True,
        "review_feedback": "Approved.",
    }

    result = aggregator_node(state)

    assert "APPROVED" in result["final_output"]
    assert "Final Report" in result["final_output"]
    assert "Approved." in result["final_output"]