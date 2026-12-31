
from langgraph.graph import StateGraph, START, END

from src.graph.state import OrchestratorState
from src.graph.nodes import (
    planner_node,
    data_analyst_node,
    insight_node,
    writer_node,
    reviewer_node,
    aggregator_node,
)
from src.graph.routing import review_router


def build_workflow(llm):
    """Build and compile the multi-agent orchestration graph."""

    graph = StateGraph(OrchestratorState)

    # Register specialist agents.
    graph.add_node(
        "planner",
        lambda state: planner_node(state, llm),
    )

    graph.add_node(
        "data_analyst",
        data_analyst_node,
    )

    graph.add_node(
        "insight",
        lambda state: insight_node(state, llm),
    )

    graph.add_node(
        "writer",
        lambda state: writer_node(state, llm),
    )

    graph.add_node(
        "reviewer",
        lambda state: reviewer_node(state, llm),
    )

    graph.add_node(
        "aggregator",
        aggregator_node,
    )

    # Main execution sequence.
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "data_analyst")
    graph.add_edge("data_analyst", "insight")
    graph.add_edge("insight", "writer")
    graph.add_edge("writer", "reviewer")

    # Supervisor-controlled review and revision.
    graph.add_conditional_edges(
        "reviewer",
        review_router,
        {
            "writer": "writer",
            "aggregate": "aggregator",
        },
    )

    graph.add_edge("aggregator", END)

    return graph.compile()
