
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


class LearnerMemory:

    def __init__(self, database_path="learner_memory.db"):

        self.database_path = str(database_path)

        self._initialize_database()

    def _connect(self):

        return sqlite3.connect(self.database_path)

    def _initialize_database(self):

        with self._connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS learning_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    learner_name TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    level TEXT NOT NULL,
                    session_notes TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def save_session(
        self,
        learner_name,
        topic,
        level,
        session_notes
    ):

        values = [
            learner_name,
            topic,
            level,
            session_notes
        ]

        if any(
            not isinstance(value, str) or not value.strip()
            for value in values
        ):
            raise ValueError(
                "All learner session fields must be non-empty strings."
            )

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        with self._connect() as connection:

            cursor = connection.execute(
                """
                INSERT INTO learning_sessions (
                    learner_name,
                    topic,
                    level,
                    session_notes,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    learner_name.strip(),
                    topic.strip(),
                    level.strip().lower(),
                    session_notes.strip(),
                    created_at
                )
            )

            return cursor.lastrowid

    def get_sessions(self, learner_name):

        if not isinstance(learner_name, str) or not learner_name.strip():
            raise ValueError("Learner name cannot be empty.")

        with self._connect() as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT *
                FROM learning_sessions
                WHERE learner_name = ?
                ORDER BY id DESC
                """,
                (learner_name.strip(),)
            ).fetchall()

            return [dict(row) for row in rows]

    def get_learning_summary(self, learner_name):

        sessions = self.get_sessions(learner_name)

        if not sessions:
            return {
                "total_sessions": 0,
                "topics": [],
                "latest_session": None
            }

        topics = list(
            dict.fromkeys(
                session["topic"]
                for session in sessions
            )
        )

        return {
            "total_sessions": len(sessions),
            "topics": topics,
            "latest_session": sessions[0]
        }
