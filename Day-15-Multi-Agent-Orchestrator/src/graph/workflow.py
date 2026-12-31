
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


def build_workflow(llm):
    """Build and compile the multi-agent orchestration graph."""

    graph = StateGraph(OrchestratorState)

    # Register specialist agents.
    graph.add_node(
        "planner",
        planner_node,
    )

    graph.add_node(
        "data_analyst",
        data_analyst_node,
    )

    graph.add_node(
        "insight",
        insight_node,
    )

    graph.add_node(
        "writer",
        lambda state: writer_node(state, llm),
    )

    graph.add_node(
        "reviewer",
        reviewer_node,
    )

    graph.add_node(
        "aggregator",
        aggregator_node,
    )

    # Sequential pipeline; only the writer calls the LLM.
    order = [START, "planner", "data_analyst", "insight",
             "writer", "reviewer", "aggregator", END]

    for source, target in zip(order, order[1:]):
        graph.add_edge(source, target)

    return graph.compile()
