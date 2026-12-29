import pytest

from src.graph.workflow import build_teaching_graph
from src.memory.learner_memory import LearnerMemory


class MockTutor:

    def explain(self, question, level):

        return f"Explanation of {question} at {level} level."


class MockPlanner:

    def create_plan(self, topic, level):

        return f"Learning roadmap for {topic} at {level} level."


@pytest.fixture
def teaching_graph(tmp_path):

    memory = LearnerMemory(
        database_path=tmp_path / "workflow.db"
    )

    return build_teaching_graph(
        tutor=MockTutor(),
        planner=MockPlanner(),
        memory=memory
    )


def test_workflow_generates_explanation(teaching_graph):

    result = teaching_graph.invoke({
        "learner_name": "Alex",
        "topic": "Python",
        "level": "beginner"
    })

    assert "Explanation of Python" in result["explanation"]


def test_workflow_generates_learning_plan(teaching_graph):

    result = teaching_graph.invoke({
        "learner_name": "Alex",
        "topic": "Python",
        "level": "beginner"
    })

    assert "Learning roadmap for Python" in result["learning_plan"]


def test_workflow_saves_learning_session(teaching_graph):

    result = teaching_graph.invoke({
        "learner_name": "Alex",
        "topic": "Python",
        "level": "beginner"
    })

    assert result["session_id"] is not None


def test_workflow_tracks_progress(teaching_graph):

    result = teaching_graph.invoke({
        "learner_name": "Alex",
        "topic": "Python",
        "level": "beginner"
    })

    assert result["progress"]["total_sessions"] == 1
    assert result["progress"]["unique_topics"] == 1


def test_workflow_returns_all_expected_fields(teaching_graph):

    result = teaching_graph.invoke({
        "learner_name": "Alex",
        "topic": "Machine Learning",
        "level": "intermediate"
    })

    expected_fields = [
        "learner_name",
        "topic",
        "level",
        "explanation",
        "learning_plan",
        "session_id",
        "progress"
    ]

    for field in expected_fields:
        assert field in result


def test_workflow_tracks_multiple_sessions(teaching_graph):

    initial_state = {
        "learner_name": "Alex",
        "topic": "Python",
        "level": "beginner"
    }

    teaching_graph.invoke(initial_state)

    result = teaching_graph.invoke({
        "learner_name": "Alex",
        "topic": "Deep Learning",
        "level": "advanced"
    })

    assert result["progress"]["total_sessions"] == 2
    assert result["progress"]["unique_topics"] == 2
    assert result["progress"]["latest_topic"] == "Deep Learning"


def test_workflow_rejects_empty_topic(teaching_graph):

    with pytest.raises(ValueError):
        teaching_graph.invoke({
            "learner_name": "Alex",
            "topic": "",
            "level": "beginner"
        })


def test_workflow_rejects_empty_learner(teaching_graph):

    with pytest.raises(ValueError):
        teaching_graph.invoke({
            "learner_name": "",
            "topic": "Python",
            "level": "beginner"
        })