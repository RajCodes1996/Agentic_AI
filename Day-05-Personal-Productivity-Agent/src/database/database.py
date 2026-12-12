
import sqlite3
from pathlib import Path


class Database:

    def __init__(self, db_path: str = "data/productivity.db"):
        self.db_path = db_path
        self._memory_connection = None

        if db_path == ":memory:":
            self._memory_connection = sqlite3.connect(":memory:")
            self._memory_connection.row_factory = sqlite3.Row
        else:
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        self.initialize()

    def get_connection(self):
        if self._memory_connection is not None:
            return self._memory_connection

        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        with self.get_connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    due_date TEXT,
                    estimated_minutes INTEGER NOT NULL,
                    importance INTEGER NOT NULL DEFAULT 3,
                    urgency INTEGER NOT NULL DEFAULT 3,
                    parent_task_id TEXT,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL
                )
                """
            )

    def close(self):
        if self._memory_connection is not None:
            self._memory_connection.close()
            self._memory_connection = None
