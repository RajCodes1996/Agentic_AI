
from pathlib import Path
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base


class DatabaseManager:

    def __init__(self, database_url: str):
        if not database_url:
            raise ValueError("Database URL cannot be empty.")

        if database_url.startswith("sqlite:///"):
            database_path = database_url.replace("sqlite:///", "", 1)

            if database_path != ":memory:":
                Path(database_path).parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

        self.engine = create_engine(
            database_url,
            connect_args=(
                {"check_same_thread": False}
                if database_url.startswith("sqlite")
                else {}
            )
        )

        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False
        )

    def create_tables(self):
        Base.metadata.create_all(bind=self.engine)

    @contextmanager
    def get_session(self):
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
        self.engine.dispose()