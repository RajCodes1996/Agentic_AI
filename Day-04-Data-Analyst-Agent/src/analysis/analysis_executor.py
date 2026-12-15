
import pandas as pd


class AnalysisExecutor:
    """Safely executes validated analytical instructions."""

    SUPPORTED_OPERATIONS = {
        "mean",
        "median",
        "sum",
        "max",
        "min",
        "count",
        "top_n",
        "group_count",
        "dataset_info",
    }

    NUMERIC_OPERATIONS = {
        "mean",
        "median",
        "sum",
        "max",
        "min",
    }

    @classmethod
    def execute(cls, instructions: dict, dataframe: pd.DataFrame) -> dict:

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a Pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Cannot execute analysis on an empty dataset.")

        if not isinstance(instructions, dict):
            raise TypeError("Instructions must be provided as a dictionary.")

        operation = instructions.get("operation")
        column = instructions.get("column")
        group_by = instructions.get("group_by")
        limit = instructions.get("limit")

        response = {
            "status": "error",
            "operation": operation,
            "column": column,
            "result": None,
            "matched_records": None,
            "message": "Unable to execute the requested operation.",
        }

        if instructions.get("status") != "success":
            response["message"] = (
                instructions.get("message")
                or "The query has not been successfully interpreted."
            )
            return response

        if operation not in cls.SUPPORTED_OPERATIONS:
            response["message"] = f"Unsupported operation: {operation!r}."
            return response

        try:
            # DATASET INFO
            if operation == "dataset_info":
                if column == "rows":
                    result = len(dataframe)
                elif column == "columns":
                    result = len(dataframe.columns)
                else:
                    result = pd.DataFrame(
                        {"column_name": [str(c) for c in dataframe.columns]}
                    )

                response.update({
                    "status": "success",
                    "result": result,
                    "message": "Dataset information retrieved.",
                })
                return response

            # GROUP COUNT
            if operation == "group_count":

                if group_by not in dataframe.columns:
                    response["message"] = (
                        f"Column '{group_by}' does not exist in the dataset."
                    )
                    return response

                result = (
                    dataframe[group_by]
                    .value_counts(dropna=False)
                    .rename_axis(group_by)
                    .reset_index(name="count")
                )

                response.update({
                    "status": "success",
                    "column": group_by,
                    "result": result,
                    "message": "Group counting completed successfully.",
                })
                return response

            if column not in dataframe.columns:
                response["message"] = (
                    f"Column '{column}' does not exist in the dataset."
                )
                return response

            series = dataframe[column]

            # NUMERICAL OPERATIONS
            if operation in cls.NUMERIC_OPERATIONS:

                if not pd.api.types.is_numeric_dtype(series):
                    response["message"] = (
                        f"Column '{column}' must be numeric "
                        f"for the '{operation}' operation."
                    )
                    return response

                valid_values = series.dropna()

                if valid_values.empty:
                    response["message"] = (
                        f"Column '{column}' has no valid values to analyze."
                    )
                    return response

                operations = {
                    "mean": valid_values.mean,
                    "median": valid_values.median,
                    "sum": valid_values.sum,
                    "max": valid_values.max,
                    "min": valid_values.min,
                }

                result = operations[operation]()

                # NEW: Preserve the original record(s) responsible
                # for maximum and minimum results.
                if operation in {"max", "min"}:

                    matching_records = dataframe.loc[
                        series.eq(result)
                    ].copy().reset_index(drop=True)

                    response["matched_records"] = matching_records

            # COUNT
            elif operation == "count":
                result = int(series.count())

            # TOP N
            elif operation == "top_n":

                if not isinstance(limit, int) or isinstance(limit, bool):
                    response["message"] = (
                        "Top N limit must be a positive integer."
                    )
                    return response

                if limit < 1:
                    response["message"] = (
                        "Top N limit must be greater than zero."
                    )
                    return response

                if series.dropna().empty:
                    response["message"] = (
                        f"Column '{column}' has no valid values to rank."
                    )
                    return response

                result = (
                    dataframe
                    .sort_values(
                        by=column,
                        ascending=False,
                        na_position="last",
                    )
                    .head(limit)
                    .reset_index(drop=True)
                )

            else:
                response["message"] = (
                    f"Unsupported operation: {operation!r}."
                )
                return response

            response.update({
                "status": "success",
                "result": result,
                "message": "Analysis executed successfully.",
            })

            if operation in {"max", "min"}:
                response["message"] = (
                    f"{'Maximum' if operation == 'max' else 'Minimum'} "
                    f"{column}: {result}. Matching record(s) retrieved."
                )

            return response

        except (TypeError, ValueError, KeyError) as exc:
            response["message"] = (
                f"Analysis could not be completed: {exc}"
            )
            return response
