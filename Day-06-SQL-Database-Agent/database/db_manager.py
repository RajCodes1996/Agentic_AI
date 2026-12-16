
import os
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, sessionmaker


Base = declarative_base()


class DatabaseManager:
    """Manages database connections, sessions, and table creation."""

    def __init__(self, database_url: str):
        if not database_url:
            raise ValueError("Database URL cannot be empty.")

        self.database_url = database_url
        self._prepare_database_directory()

        connect_args = {}

        if database_url.startswith("sqlite"):
            connect_args["check_same_thread"] = False

        self.engine = create_engine(
            database_url,
            connect_args=connect_args,
            pool_pre_ping=True,
        )

        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )

    def _prepare_database_directory(self):
        """Create the parent directory for a file-based SQLite database."""

        url = make_url(self.database_url)

        if url.get_backend_name() != "sqlite":
            return

        database_path = url.database

        if not database_path or database_path == ":memory:":
            return

        Path(database_path).expanduser().resolve().parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def create_tables(self):
        """Create all tables registered with the declarative Base."""

        Base.metadata.create_all(bind=self.engine)

    @contextmanager
    def get_session(self):
        """Provide a transactional database session."""

        session = self.SessionLocal()

        try:
            yield session
            session.commit()

        except Exception:
            session.rollback()
            raise

        finally:
            session.close()

    def dispose(self):
        """Release database connections."""

        self.engine.dispose()
