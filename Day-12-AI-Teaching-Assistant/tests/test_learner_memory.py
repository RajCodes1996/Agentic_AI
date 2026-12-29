
import pytest

from src.memory.learner_memory import LearnerMemory


@pytest.fixture
def memory(tmp_path):

    database = tmp_path / "test_memory.db"

    return LearnerMemory(database_path=database)


def test_save_learning_session(memory):

    session_id = memory.save_session(
        "Alex",
        "Python",
        "beginner",
        "Learned Python basics."
    )

    assert session_id is not None
    assert session_id > 0


def test_get_learning_sessions(memory):

    memory.save_session(
        "Alex",
        "Python",
        "beginner",
        "Learned variables."
    )

    sessions = memory.get_sessions("Alex")

    assert len(sessions) == 1
    assert sessions[0]["topic"] == "Python"


def test_memory_preserves_data(memory):

    memory.save_session(
        "Alex",
        "Machine Learning",
        "intermediate",
        "Studied regression."
    )

    new_memory_instance = LearnerMemory(
        database_path=memory.database_path
    )

    sessions = new_memory_instance.get_sessions("Alex")

    assert len(sessions) == 1
    assert sessions[0]["topic"] == "Machine Learning"


def test_get_learning_summary(memory):

    memory.save_session(
        "Alex",
        "Python",
        "beginner",
        "Learned variables."
    )

    memory.save_session(
        "Alex",
        "Machine Learning",
        "intermediate",
        "Learned regression."
    )

    summary = memory.get_learning_summary("Alex")

    assert summary["total_sessions"] == 2
    assert "Python" in summary["topics"]
    assert "Machine Learning" in summary["topics"]


def test_get_sessions_rejects_empty_name(memory):

    with pytest.raises(ValueError):
        memory.get_sessions("")


@pytest.mark.parametrize(
    "value",
    ["", "   ", None]
)
def test_save_session_rejects_empty_fields(memory, value):

    with pytest.raises(ValueError):
        memory.save_session(
            "Alex",
            value,
            "beginner",
            "Some notes."
        )


def test_get_summary_for_new_learner(memory):

    summary = memory.get_learning_summary("New Learner")

    assert summary["total_sessions"] == 0
    assert summary["topics"] == []
    assert summary["latest_session"] is None
