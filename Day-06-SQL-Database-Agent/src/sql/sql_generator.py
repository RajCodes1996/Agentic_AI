
import re

from database.schema_inspector import SchemaInspector
from src.llm.llm_client import LLMClient


class SQLGenerator:
    """Converts natural-language questions into SQL queries."""

    SYSTEM_INSTRUCTION = """
You are an expert SQL query generator.

Your task is to convert natural-language questions into SQL.

STRICT RULES:

1. Generate SQL using only the supplied database schema.
2. Generate only one SQL statement.
3. Only generate read-only SELECT queries.
4. Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, TRUNCATE, REPLACE, or other modifying statements.
5. Never invent table names or column names.
6. Do not use Markdown code fences.
7. Return only the SQL query.
8. If the question cannot be answered using the schema,
   respond with: INVALID_QUERY

Database dialect: SQLite.
"""

    def __init__(
        self,
        db,
        llm_client=None,
    ):
        self.schema_inspector = SchemaInspector(db)
        self.llm = llm_client or LLMClient()

    def generate(self, question: str) -> str:
        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        schema = self.schema_inspector.format_schema()

        prompt = f"""
{self.SYSTEM_INSTRUCTION}

DATABASE SCHEMA:

{schema}

USER QUESTION:

{question.strip()}

SQL QUERY:
"""

        response = self.llm.generate(prompt)

        return self._clean_response(response)

    @staticmethod
    def _clean_response(response: str) -> str:
        if not response or not response.strip():
            raise ValueError("LLM returned an empty SQL response.")

        cleaned = response.strip()

        cleaned = re.sub(
            r"^```(?:sql)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )

        cleaned = re.sub(r"\s*```$", "", cleaned)

        cleaned = cleaned.strip()

        if cleaned.upper() == "INVALID_QUERY":
            return "INVALID_QUERY"

        return cleaned
