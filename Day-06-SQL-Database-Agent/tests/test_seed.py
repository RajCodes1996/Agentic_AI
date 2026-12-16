
from sqlalchemy import func, select

from database.db_manager import DatabaseManager
from database.models import Department, Employee, Project
from database.seed import seed_database


def test_seed_database_inserts_sample_records(tmp_path):
    db_path = tmp_path / "seed_test.db"
    db = DatabaseManager(f"sqlite:///{db_path.as_posix()}")

    try:
        seed_database(db)

        with db.get_session() as session:
            department_count = session.scalar(
                select(func.count()).select_from(Department)
            )
            employee_count = session.scalar(
                select(func.count()).select_from(Employee)
            )
            project_count = session.scalar(
                select(func.count()).select_from(Project)
            )

            assert department_count == 4
            assert employee_count == 8
            assert project_count == 5

    finally:
        db.dispose()


def test_seed_database_is_idempotent(tmp_path):
    db_path = tmp_path / "idempotent_test.db"
    db = DatabaseManager(f"sqlite:///{db_path.as_posix()}")

    try:
        seed_database(db)
        seed_database(db)

        with db.get_session() as session:
            assert session.scalar(
                select(func.count()).select_from(Department)
            ) == 4

            assert session.scalar(
                select(func.count()).select_from(Employee)
            ) == 8

            assert session.scalar(
                select(func.count()).select_from(Project)
            ) == 5

    finally:
        db.dispose()
