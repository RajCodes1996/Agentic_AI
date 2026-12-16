
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from database.db_manager import DatabaseManager
from database.models import Department, Employee, Project


def test_create_company_tables(tmp_path):
    db_path = tmp_path / "company_test.db"
    db = DatabaseManager(f"sqlite:///{db_path.as_posix()}")

    try:
        db.create_tables()

        with db.get_session() as session:
            department = Department(
                name="Engineering",
                location="Bangalore",
            )
            session.add(department)
            session.flush()

            employee = Employee(
                name="Aarav Sharma",
                email="aarav@example.com",
                job_title="Python Developer",
                salary=Decimal("85000.00"),
                hire_date=date(2024, 1, 15),
                department_id=department.id,
            )

            project = Project(
                name="AI Analytics Platform",
                description="Internal analytics platform",
                budget=Decimal("500000.00"),
                status="Active",
                department_id=department.id,
            )

            session.add_all([employee, project])

        with db.get_session() as session:
            employees = session.scalars(select(Employee)).all()
            projects = session.scalars(select(Project)).all()
            departments = session.scalars(select(Department)).all()

            assert len(employees) == 1
            assert employees[0].name == "Aarav Sharma"
            assert employees[0].salary == Decimal("85000.00")

            assert len(projects) == 1
            assert projects[0].name == "AI Analytics Platform"

            assert len(departments) == 1
            assert departments[0].name == "Engineering"

    finally:
        db.dispose()


def test_department_relationships(tmp_path):
    db_path = tmp_path / "relationships.db"
    db = DatabaseManager(f"sqlite:///{db_path.as_posix()}")

    try:
        db.create_tables()

        with db.get_session() as session:
            department = Department(
                name="Data Science",
                location="Delhi",
            )
            session.add(department)
            session.flush()

            session.add(
                Employee(
                    name="Meera Singh",
                    email="meera@example.com",
                    job_title="Data Scientist",
                    salary=Decimal("95000.00"),
                    hire_date=date(2023, 6, 1),
                    department_id=department.id,
                )
            )

        with db.get_session() as session:
            department = session.scalar(
                select(Department).where(
                    Department.name == "Data Science"
                )
            )

            assert department is not None
            assert len(department.employees) == 1
            assert department.employees[0].name == "Meera Singh"

    finally:
        db.dispose()
