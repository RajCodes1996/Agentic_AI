
from sqlalchemy import inspect

from database.db_manager import DatabaseManager


class SchemaInspector:
    """Inspects database tables, columns, and relationships."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_schema(self) -> dict:
        """Return structured metadata for all database tables."""

        inspector = inspect(self.db.engine)
        schema = {}

        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            foreign_keys = inspector.get_foreign_keys(table_name)
            primary_keys = inspector.get_pk_constraint(table_name)

            schema[table_name] = {
                "columns": [
                    {
                        "name": column["name"],
                        "type": str(column["type"]),
                        "nullable": column["nullable"],
                        "primary_key": (
                            column["name"]
                            in primary_keys.get("constrained_columns", [])
                        ),
                    }
                    for column in columns
                ],
                "foreign_keys": [
                    {
                        "column": fk["constrained_columns"],
                        "references_table": fk["referred_table"],
                        "references_column": fk["referred_columns"],
                    }
                    for fk in foreign_keys
                ],
            }

        return schema

    def format_schema(self) -> str:
        """Convert schema metadata into readable text for an LLM."""

        schema = self.get_schema()
        sections = []

        for table_name, details in schema.items():
            lines = [f"Table: {table_name}", "Columns:"]

            for column in details["columns"]:
                nullable = "NULL" if column["nullable"] else "NOT NULL"
                primary_key = " PRIMARY KEY" if column["primary_key"] else ""

                lines.append(
                    f"  - {column['name']} ({column['type']}) "
                    f"{nullable}{primary_key}"
                )

            if details["foreign_keys"]:
                lines.append("Relationships:")

                for fk in details["foreign_keys"]:
                    lines.append(
                        f"  - {fk['column']} -> "
                        f"{fk['references_table']}."
                        f"{fk['references_column']}"
                    )

            sections.append("\n".join(lines))

        return "\n\n".join(sections)
