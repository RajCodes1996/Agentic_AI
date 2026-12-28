
from unittest.mock import patch

import pytest

from src.graph.workflow import run_research


def test_run_research_rejects_empty_topic():

    with pytest.raises(ValueError, match="cannot be empty"):
        run_research("")


def test_run_research_rejects_whitespace_topic():

    with pytest.raises(ValueError, match="cannot be empty"):
        run_research("   ")


def test_run_research_rejects_none_topic():

    with pytest.raises(ValueError, match="cannot be empty"):
        run_research(None)


@patch("src.graph.workflow.build_research_graph")
def test_run_research_invokes_graph(mock_build):

    mock_graph = mock_build.return_value

    expected_result = {
        "topic": "AI in healthcare",
        "final_report": "# AI Research Report",
        "review_approved": True
    }

    mock_graph.invoke.return_value = expected_result

    result = run_research(
        "AI in healthcare",
        provider="ollama"
    )

    assert result == expected_result

    mock_graph.invoke.assert_called_once_with({
        "topic": "AI in healthcare",
        "provider": "ollama",
        "revision_count": 0
    })


@patch("src.graph.workflow.build_research_graph")
def test_run_research_strips_topic_whitespace(mock_build):

    mock_graph = mock_build.return_value

    run_research("  AI in healthcare  ")

    mock_graph.invoke.assert_called_once_with({
        "topic": "AI in healthcare",
        "provider": None,
        "revision_count": 0
    })
