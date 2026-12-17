from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

from src.sql.sql_validator import SQLValidator


class QueryExecutor:
    """Safely executes read-only SQL queries."""

    def __init__(self, db, max_rows=500):
        if max_rows < 1:
            raise ValueError("max_rows must be positive.")

        url = make_url(db.database_url)

        if url.get_backend_name() != "sqlite":
            raise ValueError(
                "Read-only executor currently supports SQLite only."
            )

        database_path = url.database

        if not database_path or database_path == ":memory:":
            raise ValueError(
                "Read-only execution requires a file-based SQLite database."
            )

        path = Path(database_path).expanduser().resolve()

        if not path.exists():
            raise FileNotFoundError(
                f"Database file not found: {path}"
            )

        self.validator = SQLValidator()
        self.max_rows = max_rows

        readonly_url = f"sqlite:///file:{path.as_posix()}?mode=ro&uri=true"

        self.engine = create_engine(
            readonly_url,
            poolclass=NullPool,
            connect_args={"check_same_thread": False},
        )

    def execute(self, query: str) -> dict:
        """Validate and execute one read-only SQL statement."""

        try:
            # Security validation must happen before execution.
            self.validator.validate(query)

            with self.engine.connect() as connection:
                result = connection.execute(text(query))

                columns = list(result.keys())
                rows = result.fetchmany(self.max_rows + 1)

                truncated = len(rows) > self.max_rows
                rows = rows[:self.max_rows]

                data = [
                    dict(zip(columns, row))
                    for row in rows
                ]

                return {
                    "success": True,
                    "columns": columns,
                    "rows": data,
                    "row_count": len(data),
                    "truncated": truncated,
                    "error": None,
                }

        except ValueError as exc:
            return {
                "success": False,
                "columns": [],
                "rows": [],
                "row_count": 0,
                "truncated": False,
                "error": str(exc),
            }

        except Exception:
            return {
                "success": False,
                "columns": [],
                "rows": [],
                "row_count": 0,
                "truncated": False,
                "error": "Query execution failed. Check the SQL and database schema.",
            }

    def dispose(self):
        """Close the read-only database engine."""

        self.engine.dispose()