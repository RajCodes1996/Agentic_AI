
from langgraph.graph import StateGraph, START, END

from src.graph.state import ResearchState
from src.agents.planner_agent import PlannerAgent
from src.agents.research_agent import ResearchAgent
from src.agents.analysis_agent import AnalysisAgent
from src.agents.writer_agent import WriterAgent
from src.agents.reviewer_agent import ReviewerAgent


MAX_REVISIONS = 1


def planner_node(state: ResearchState):
    agent = PlannerAgent(provider=state.get("provider"))

    plan = agent.plan(state.get("topic", ""))

    return {
        "research_plan": plan
    }


def research_node(state: ResearchState):
    agent = ResearchAgent(provider=state.get("provider"))

    findings = agent.research(
        state.get("research_plan", [])
    )

    return {
        "research_findings": findings
    }


def analysis_node(state: ResearchState):
    agent = AnalysisAgent(provider=state.get("provider"))

    result = agent.analyze(
        state.get("research_findings", [])
    )

    return result


def writer_node(state: ResearchState):
    agent = WriterAgent(provider=state.get("provider"))

    report = agent.write(
        topic=state.get("topic", ""),
        research_findings=state.get("research_findings", []),
        analysis=state.get("analysis", ""),
        key_insights=state.get("key_insights", []),
        review_feedback=state.get("review_feedback")
    )

    return {
        "report": report
    }


def reviewer_node(state: ResearchState):
    agent = ReviewerAgent(provider=state.get("provider"))

    result = agent.review(
        state.get("report", "")
    )

    revision_count = state.get("revision_count", 0)

    if not result["review_approved"]:
        revision_count += 1

    return {
        "review_feedback": result["review_feedback"],
        "review_approved": result["review_approved"],
        "revision_count": revision_count
    }


def route_after_review(state: ResearchState):

    if state.get("review_approved"):
        return "finalize"

    if state.get("revision_count", 0) <= MAX_REVISIONS:
        return "revise"

    return "finalize"


def finalize_node(state: ResearchState):
    return {
        "final_report": state.get("report", "")
    }


def build_research_graph():

    workflow = StateGraph(ResearchState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("researcher", research_node)
    workflow.add_node("analyst", analysis_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("reviewer", reviewer_node)
    workflow.add_node("finalize", finalize_node)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "analyst")
    workflow.add_edge("analyst", "writer")
    workflow.add_edge("writer", "reviewer")

    workflow.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "revise": "writer",
            "finalize": "finalize"
        }
    )

    workflow.add_edge("finalize", END)

    return workflow.compile()


def run_research(topic, provider=None):

    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Research topic cannot be empty.")

    graph = build_research_graph()

    initial_state: ResearchState = {
        "topic": topic.strip(),
        "provider": provider,
        "revision_count": 0
    }

    return graph.invoke(initial_state)