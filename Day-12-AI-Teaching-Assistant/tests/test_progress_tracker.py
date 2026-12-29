
import pytest

from src.memory.learner_memory import LearnerMemory
from src.services.progress_tracker import ProgressTracker


@pytest.fixture
def tracker(tmp_path):

    memory = LearnerMemory(
        database_path=tmp_path / "progress.db"
    )

    return ProgressTracker(memory=memory)


def test_progress_for_new_learner(tracker):

    progress = tracker.get_progress("Alex")

    assert progress["total_sessions"] == 0
    assert progress["unique_topics"] == 0
    assert progress["topics"] == []
    assert progress["latest_topic"] is None


def test_progress_counts_sessions(tracker):

    tracker.memory.save_session(
        "Alex", "Python", "beginner", "Learned variables."
    )

    tracker.memory.save_session(
        "Alex", "Machine Learning", "intermediate",
        "Learned regression."
    )

    progress = tracker.get_progress("Alex")

    assert progress["total_sessions"] == 2
    assert progress["unique_topics"] == 2


def test_progress_tracks_unique_topics(tracker):

    tracker.memory.save_session(
        "Alex", "Python", "beginner", "Learned variables."
    )

    tracker.memory.save_session(
        "Alex", "Python", "beginner", "Learned functions."
    )

    progress = tracker.get_progress("Alex")

    assert progress["total_sessions"] == 2
    assert progress["unique_topics"] == 1


def test_progress_identifies_latest_topic(tracker):

    tracker.memory.save_session(
        "Alex", "Python", "beginner", "Learned variables."
    )

    tracker.memory.save_session(
        "Alex", "Deep Learning", "advanced", "Studied CNNs."
    )

    progress = tracker.get_progress("Alex")

    assert progress["latest_topic"] == "Deep Learning"


def test_progress_includes_session_history(tracker):

    tracker.memory.save_session(
        "Alex", "Python", "beginner", "Learned variables."
    )

    progress = tracker.get_progress("Alex")

    assert len(progress["session_history"]) == 1


@pytest.mark.parametrize(
    "learner_name",
    ["", "   ", None]
)
def test_progress_rejects_invalid_learner(tracker, learner_name):

    with pytest.raises(ValueError):
        tracker.get_progress(learner_name)
