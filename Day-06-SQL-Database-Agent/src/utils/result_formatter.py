
import pandas as pd


class ResultFormatter:
    """Format SQL execution results for display in the application."""

    @staticmethod
    def to_dataframe(result: dict) -> pd.DataFrame:
        """Convert successful SQL results into a DataFrame."""
        if not result.get("success"):
            return pd.DataFrame()

        return pd.DataFrame(
            result.get("rows", []),
            columns=result.get("columns", [])
        )

    @staticmethod
    def format_summary(result: dict) -> str:
        """Generate a short human-readable execution summary."""

        if not result.get("success"):
            return f"Query failed: {result.get('error', 'Unknown error')}"

        row_count = result.get("row_count", 0)

        if row_count == 0:
            summary = "Query executed successfully. No records found."
        else:
            summary = (
                f"Query executed successfully. "
                f"Retrieved {row_count} record(s)."
            )

        if result.get("truncated"):
            summary += " Results were truncated to the configured row limit."

        return summary

    def format_result(self, result: dict) -> dict:
        """Return both the DataFrame and readable summary."""
        return {
            "dataframe": self.to_dataframe(result),
            "summary": self.format_summary(result)
        }