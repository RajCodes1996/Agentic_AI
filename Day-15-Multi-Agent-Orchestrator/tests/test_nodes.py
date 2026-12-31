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
    llm = FakeLLM(
        '{"objective":"Analyze sales",'
        '"steps":["Inspect data","Identify trends"]}'
    )

    result = planner_node(sample_state, llm)

    assert result["plan"]["objective"] == "Analyze sales"
    assert len(result["plan"]["steps"]) == 2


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
    llm = FakeLLM(
        '{"key_findings":["Sales vary by product"],'
        '"recommendations":["Review product performance"]}'
    )

    sample_state["dataset_summary"] = {"rows": 4}

    result = insight_node(sample_state, llm)

    assert len(result["insights"]["key_findings"]) == 1
    assert len(result["insights"]["recommendations"]) == 1


def test_writer_node(sample_state):
    llm = FakeLLM("# Business Report\n\nSales analysis.")

    result = writer_node(sample_state, llm)

    assert "Business Report" in result["report"]


def test_reviewer_node(sample_state):
    llm = FakeLLM(
        '{"approved":true,'
        '"feedback":"Report meets requirements",'
        '"suggestions":[]}'
    )

    sample_state["review_attempts"] = 0

    result = reviewer_node(sample_state, llm)

    assert result["review_approved"] is True
    assert result["review_attempts"] == 1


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