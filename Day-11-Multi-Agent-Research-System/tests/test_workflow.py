
from unittest.mock import patch

import pytest

from src.graph.workflow import (
    run_research,
    route_after_review,
    MAX_REVISIONS
)


def test_route_after_review_approved():

    state = {
        "review_approved": True,
        "revision_count": 0
    }

    assert route_after_review(state) == "finalize"


def test_route_after_review_rejected():

    state = {
        "review_approved": False,
        "revision_count": 0
    }

    assert route_after_review(state) == "revise"


def test_route_after_review_max_revisions():

    state = {
        "review_approved": False,
        "revision_count": MAX_REVISIONS
    }

    assert route_after_review(state) == "revise"


def test_route_after_review_exceeds_max_revisions():

    state = {
        "review_approved": False,
        "revision_count": MAX_REVISIONS + 1
    }

    assert route_after_review(state) == "finalize"


def test_run_research_rejects_empty_topic():

    with pytest.raises(ValueError, match="cannot be empty"):
        run_research("")


def test_run_research_rejects_whitespace_topic():

    with pytest.raises(ValueError, match="cannot be empty"):
        run_research("   ")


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
        provider="groq"
    )

    assert result == expected_result

    mock_graph.invoke.assert_called_once_with({
        "topic": "AI in healthcare",
        "provider": "groq",
        "revision_count": 0
    })
