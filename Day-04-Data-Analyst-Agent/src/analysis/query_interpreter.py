
import re

import pandas as pd


class QueryInterpreter:
    """
    Converts supported natural-language questions into
    structured instructions for safe Pandas execution.

    This class only interprets queries. It does not execute
    arbitrary Python code or perform DataFrame calculations.
    """

    OPERATIONS = {
        "average": "mean",
        "avg": "mean",
        "mean": "mean",
        "median": "median",
        "sum": "sum",
        "total": "sum",
        "highest": "max",
        "maximum": "max",
        "max": "max",
        "lowest": "min",
        "minimum": "min",
        "min": "min",
        "count": "count",
    }

    @staticmethod
    def _normalize(text: str) -> str:
        """Normalize text for case-insensitive matching."""
        text = str(text).lower()
        return re.sub(r"[^a-z0-9]+", " ", text).strip()

    @classmethod
    def _find_column(cls, query: str, columns: list) -> str | None:
        """Find the best matching DataFrame column in a query."""
        normalized_query = cls._normalize(query)
        matches = []

        for column in columns:
            normalized_column = cls._normalize(column)

            if not normalized_column:
                continue

            # Support common singular/plural references.
            if normalized_column.endswith("y"):
                plural_column = normalized_column[:-1] + "ies"
            elif normalized_column.endswith(("s", "x", "z", "ch", "sh")):
                plural_column = normalized_column + "es"
            else:
                plural_column = normalized_column + "s"

            candidates = {normalized_column, plural_column}

            for candidate in candidates:
                if re.search(
                    rf"\b{re.escape(candidate)}\b",
                    normalized_query
                ):
                    matches.append((len(normalized_column), column))
                    break

        if not matches:
            return None

        # Prefer the longest matching column name.
        matches.sort(key=lambda item: item[0], reverse=True)
        return matches[0][1]

    @staticmethod
    def _find_dataset_info(query: str) -> str | None:
        """Detect questions about row count, column count or column names."""
        dataset = r"(?: (?:in|of) (?:the |this |my )?(?:dataset|data|file|table))?"
        count = (
            r"(?:how many|(?:what is the )?(?:total )?(?:number|count) of|total) "
            r"(columns|rows|records)(?: are)?(?: there)?"
            rf"{dataset}(?: does (?:the |this |my )?(?:dataset|data|file|table) have)?"
        )
        match = re.fullmatch(count, query)

        if match:
            return "columns" if match.group(1) == "columns" else "rows"

        names = (
            r"(?:(?:what are|list|show|show me|give me) (?:all )?(?:the )?)?"
            rf"(?:column names|columns){dataset}"
        )

        if re.fullmatch(names, query):
            return "column_names"

        return None

    @classmethod
    def interpret(cls, query: str, dataframe: pd.DataFrame) -> dict:
        """
        Convert a natural-language query into a structured instruction.

        Possible statuses:
        - success
        - needs_clarification
        - unsupported
        """
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a Pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Cannot interpret queries on an empty dataset.")

        normalized_query = cls._normalize(query)
        columns = dataframe.columns.tolist()

        result = {
            "operation": None,
            "column": None,
            "group_by": None,
            "limit": None,
            "status": "unsupported",
            "message": "Unable to understand the requested operation.",
        }

        # Questions about the dataset itself. Full-query matching keeps
        # filtered questions (e.g. "how many rows have ...") out.
        info = cls._find_dataset_info(normalized_query)

        if info:
            result.update({
                "operation": "dataset_info",
                "column": info,
                "status": "success",
                "message": "Dataset question interpreted successfully.",
            })
            return result

        # Identify a referenced dataset column.
        column = cls._find_column(normalized_query, columns)
        result["column"] = column

        # 1. Top N requests.
        top_match = re.search(r"\btop\s+(\d+)\b", normalized_query)

        if top_match:
            limit = int(top_match.group(1))
            result["operation"] = "top_n"
            result["limit"] = limit

            if limit < 1:
                result["status"] = "needs_clarification"
                result["message"] = "The requested limit must be greater than zero."
                return result

            if column is None:
                result["status"] = "needs_clarification"
                result["message"] = (
                    "Please specify which dataset column to rank."
                )
                return result

            result["status"] = "success"
            result["message"] = "Top N request interpreted successfully."
            return result

        # 2. Group-wise counting.
        is_group_count = (
            "most employees" in normalized_query
            or "most records" in normalized_query
            or "count by" in normalized_query
            or "group by" in normalized_query
        )

        if is_group_count:
            # Prefer the column mentioned after "by".
            by_match = re.search(r"\bby\s+(.+)$", normalized_query)
            group_column = (
                cls._find_column(by_match.group(1), columns)
                if by_match
                else None
            )

            if group_column is None:
                result["status"] = "needs_clarification"
                result["message"] = (
                    "Please specify a valid column to group by."
                )
                return result

            result["operation"] = "group_count"
            result["group_by"] = group_column
            result["column"] = None
            result["status"] = "success"
            result["message"] = "Group counting interpreted successfully."
            return result

        # 3. Standard aggregation.
        for keyword in sorted(cls.OPERATIONS, key=len, reverse=True):
            if re.search(
                rf"\b{re.escape(keyword)}\b",
                normalized_query
            ):
                result["operation"] = cls.OPERATIONS[keyword]
                break

        if result["operation"] is None:
            result["message"] = (
                "Unsupported operation. Try average, median, sum, "
                "count, highest, lowest or top N."
            )
            return result

        if column is None:
            result["status"] = "needs_clarification"
            result["message"] = (
                "Please specify a valid column from the dataset."
            )
            return result

        # Validate numeric requirements for mathematical aggregations.
        if result["operation"] in {"mean", "median", "sum", "min", "max"}:
            if not pd.api.types.is_numeric_dtype(dataframe[column]):
                result["status"] = "needs_clarification"
                result["message"] = (
                    f"The column '{column}' must be numeric "
                    "for this operation."
                )
                return result

        result["status"] = "success"
        result["message"] = "Query interpreted successfully."

        return result
