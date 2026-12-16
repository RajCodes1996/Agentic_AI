
from database.db_manager import DatabaseManager
from database.seed import seed_database
from database.schema_inspector import SchemaInspector


def create_seeded_database(tmp_path):
    db_path = tmp_path / "schema_test.db"
    db = DatabaseManager(f"sqlite:///{db_path.as_posix()}")
    seed_database(db)
    return db


def test_schema_inspector_finds_all_tables(tmp_path):
    db = create_seeded_database(tmp_path)

    try:
        inspector = SchemaInspector(db)
        schema = inspector.get_schema()

        assert "departments" in schema
        assert "employees" in schema
        assert "projects" in schema

    finally:
        db.dispose()


def test_schema_inspector_finds_employee_columns(tmp_path):
    db = create_seeded_database(tmp_path)

    try:
        inspector = SchemaInspector(db)
        schema = inspector.get_schema()

        employee_columns = {
            column["name"]
            for column in schema["employees"]["columns"]
        }

        assert "name" in employee_columns
        assert "email" in employee_columns
        assert "salary" in employee_columns
        assert "department_id" in employee_columns

    finally:
        db.dispose()


def test_schema_inspector_finds_foreign_keys(tmp_path):
    db = create_seeded_database(tmp_path)

    try:
        inspector = SchemaInspector(db)
        schema = inspector.get_schema()

        employee_foreign_keys = schema["employees"]["foreign_keys"]

        assert any(
            fk["references_table"] == "departments"
            for fk in employee_foreign_keys
        )

    finally:
        db.dispose()


def test_schema_formatter_returns_readable_text(tmp_path):
    db = create_seeded_database(tmp_path)

    try:
        inspector = SchemaInspector(db)
        formatted_schema = inspector.format_schema()

        assert "Table: employees" in formatted_schema
        assert "salary" in formatted_schema
        assert "departments" in formatted_schema

    finally:
        db.dispose()
