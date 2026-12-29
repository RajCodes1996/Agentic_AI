
from src.memory.learner_memory import LearnerMemory


class ProgressTracker:

    def __init__(self, memory=None):

        self.memory = memory or LearnerMemory()

    def get_progress(self, learner_name):

        if not isinstance(learner_name, str) or not learner_name.strip():
            raise ValueError("Learner name cannot be empty.")

        summary = self.memory.get_learning_summary(
            learner_name.strip()
        )

        sessions = self.memory.get_sessions(
            learner_name.strip()
        )

        return {
            "learner_name": learner_name.strip(),
            "total_sessions": summary["total_sessions"],
            "unique_topics": len(summary["topics"]),
            "topics": summary["topics"],
            "latest_topic": (
                summary["latest_session"]["topic"]
                if summary["latest_session"]
                else None
            ),
            "session_history": sessions
        }
