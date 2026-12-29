from langgraph.graph import StateGraph, START, END

from src.graph.state import TeachingState

from src.agents.tutor_agent import TutorAgent
from src.agents.learning_planner_agent import LearningPlannerAgent

from src.memory.learner_memory import LearnerMemory
from src.services.progress_tracker import ProgressTracker


def build_teaching_graph(
    tutor=None,
    planner=None,
    memory=None,
    tracker=None
):

    tutor = tutor or TutorAgent()
    planner = planner or LearningPlannerAgent()

    memory = memory or LearnerMemory()

    tracker = tracker or ProgressTracker(
        memory=memory
    )

    def tutor_node(state: TeachingState):

        explanation = tutor.explain(
            state["topic"],
            state["level"]
        )

        return {
            "explanation": explanation
        }

    def planner_node(state: TeachingState):

        learning_plan = planner.create_plan(
            state["topic"],
            state["level"]
        )

        return {
            "learning_plan": learning_plan
        }

    def memory_node(state: TeachingState):

        session_notes = (
            "EXPLANATION:\n"
            + state["explanation"]
            + "\n\nLEARNING PLAN:\n"
            + state["learning_plan"]
        )

        session_id = memory.save_session(
            learner_name=state["learner_name"],
            topic=state["topic"],
            level=state["level"],
            session_notes=session_notes
        )

        return {
            "session_id": session_id
        }

    def progress_node(state: TeachingState):

        progress = tracker.get_progress(
            state["learner_name"]
        )

        return {
            "progress": progress
        }

    graph = StateGraph(TeachingState)

    graph.add_node("tutor", tutor_node)
    graph.add_node("planner", planner_node)
    graph.add_node("memory", memory_node)
    graph.add_node("progress", progress_node)

    graph.add_edge(START, "tutor")
    graph.add_edge("tutor", "planner")
    graph.add_edge("planner", "memory")
    graph.add_edge("memory", "progress")
    graph.add_edge("progress", END)

    return graph.compile()