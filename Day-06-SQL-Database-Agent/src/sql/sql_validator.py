
import sqlglot
from sqlglot import exp


class SQLValidator:
    """Validates SQL queries and permits read-only SELECT statements."""

    BLOCKED_EXPRESSIONS = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Create,
        exp.Alter,
        exp.Command,
    )

    def validate(self, query: str) -> bool:
        """Return True only for a single, valid read-only SELECT."""

        if not query or not query.strip():
            raise ValueError("SQL query cannot be empty.")

        try:
            statements = sqlglot.parse(query, read="sqlite")
        except sqlglot.errors.ParseError as exc:
            raise ValueError("Invalid SQL syntax.") from exc

        if len(statements) != 1 or statements[0] is None:
            raise ValueError("Only one SQL statement is allowed.")

        statement = statements[0]

        if not isinstance(statement, exp.Select):
            raise ValueError("Only SELECT statements are permitted.")

        for node in statement.walk():
            if isinstance(node, self.BLOCKED_EXPRESSIONS):
                raise ValueError(
                    "Query contains a prohibited SQL operation."
                )

        return True