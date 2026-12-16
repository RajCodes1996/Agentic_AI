
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from database.db_manager import DatabaseManager
from database.models import Department, Employee, Project


def seed_database(db: DatabaseManager) -> None:
    """Insert sample company data without duplicating existing records."""

    db.create_tables()

    with db.get_session() as session:
        department_data = [
            ("Engineering", "Bangalore"),
            ("Data Science", "Delhi"),
            ("Human Resources", "Mumbai"),
            ("Finance", "Hyderabad"),
        ]

        for name, location in department_data:
            existing = session.scalar(
                select(Department).where(Department.name == name)
            )

            if existing is None:
                session.add(
                    Department(name=name, location=location)
                )

        session.flush()

        departments = {
            department.name: department.id
            for department in session.scalars(select(Department)).all()
        }

        employee_data = [
            ("Aarav Sharma", "aarav@example.com", "Python Developer",
             "85000.00", date(2023, 1, 15), "Engineering"),
            ("Priya Verma", "priya@example.com", "Senior Developer",
             "120000.00", date(2021, 5, 10), "Engineering"),
            ("Rahul Mehta", "rahul@example.com", "Data Scientist",
             "105000.00", date(2022, 3, 20), "Data Science"),
            ("Ananya Gupta", "ananya@example.com", "ML Engineer",
             "115000.00", date(2021, 8, 12), "Data Science"),
            ("Vikram Singh", "vikram@example.com", "HR Manager",
             "75000.00", date(2020, 2, 1), "Human Resources"),
            ("Neha Kapoor", "neha@example.com", "HR Executive",
             "55000.00", date(2023, 7, 5), "Human Resources"),
            ("Rohan Das", "rohan@example.com", "Financial Analyst",
             "90000.00", date(2022, 11, 18), "Finance"),
            ("Ishita Roy", "ishita@example.com", "Accountant",
             "65000.00", date(2024, 1, 8), "Finance"),
        ]

        for name, email, title, salary, hire_date, department in employee_data:
            existing = session.scalar(
                select(Employee).where(Employee.email == email)
            )

            if existing is None:
                session.add(
                    Employee(
                        name=name,
                        email=email,
                        job_title=title,
                        salary=Decimal(salary),
                        hire_date=hire_date,
                        department_id=departments[department],
                    )
                )

        project_data = [
            ("AI Analytics Platform", "Business intelligence platform",
             "500000.00", "Active", "Data Science"),
            ("Customer Portal", "Customer-facing web application",
             "300000.00", "Active", "Engineering"),
            ("Recruitment Automation", "Automated recruitment workflow",
             "150000.00", "Planning", "Human Resources"),
            ("Financial Dashboard", "Financial reporting dashboard",
             "200000.00", "Active", "Finance"),
            ("Recommendation Engine", "Personalized recommendation system",
             "400000.00", "Completed", "Data Science"),
        ]

        for name, description, budget, status, department in project_data:
            existing = session.scalar(
                select(Project).where(Project.name == name)
            )

            if existing is None:
                session.add(
                    Project(
                        name=name,
                        description=description,
                        budget=Decimal(budget),
                        status=status,
                        department_id=departments[department],
                    )
                )
