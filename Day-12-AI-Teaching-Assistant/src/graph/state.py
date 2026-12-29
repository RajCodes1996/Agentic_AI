from typing import TypedDict


class TeachingState(TypedDict, total=False):

    learner_name: str
    topic: str
    level: str

    explanation: str
    learning_plan: str

    session_id: int
    progress: dict