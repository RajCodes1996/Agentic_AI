import pandas as pd

class DataProfiler:
    """Generates structural and statistical profiles of datasets."""

    @staticmethod
    def profile(dataframe: pd.DataFrame) -> dict:
        """
        Generate a comprehensive dataset profile.

        Args:
            dataframe: Input Pandas DataFrame.

        Returns:
            dict: Dataset structure and statistical summaries.
        """

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a Pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Cannot profile an empty dataset.")

        # ----------------------------------
        # Dataset dimensions
        # ----------------------------------

        total_rows, total_columns = dataframe.shape

        # ----------------------------------
        # Column classification
        # ----------------------------------

        numerical_columns = dataframe.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_columns = [
            column
            for column in dataframe.columns
            if (
                pd.api.types.is_object_dtype(dataframe[column].dtype)
                or pd.api.types.is_string_dtype(dataframe[column].dtype)
                or isinstance(dataframe[column].dtype, pd.CategoricalDtype)
                or pd.api.types.is_bool_dtype(dataframe[column].dtype)
            )
        ]

        datetime_columns = dataframe.select_dtypes(
            include=["datetime"]
        ).columns.tolist()

        # ----------------------------------
        # Numerical statistics
        # ----------------------------------

        numerical_summary = {}

        for column in numerical_columns:
            series = dataframe[column]

            numerical_summary[column] = {
                "count": int(series.count()),
                "mean": float(series.mean())
                if pd.notna(series.mean()) else None,
                "median": float(series.median())
                if pd.notna(series.median()) else None,
                "std": float(series.std())
                if pd.notna(series.std()) else None,
                "min": float(series.min())
                if pd.notna(series.min()) else None,
                "max": float(series.max())
                if pd.notna(series.max()) else None,
                "unique_values": int(series.nunique())
            }

        # ----------------------------------
        # Categorical statistics
        # ----------------------------------

        categorical_summary = {}

        for column in categorical_columns:
            series = dataframe[column]

            value_counts = series.value_counts(
                dropna=False
            ).head(10)

            categorical_summary[column] = {
                "count": int(series.count()),
                "unique_values": int(series.nunique()),
                "most_frequent": (
                    str(series.mode(dropna=True).iloc[0])
                    if not series.mode(dropna=True).empty
                    else None
                ),
                "top_values": {
                    str(key): int(value)
                    for key, value in value_counts.items()
                }
            }

        # ----------------------------------
        # Column data types
        # ----------------------------------

        column_types = {
            column: str(dtype)
            for column, dtype in dataframe.dtypes.items()
        }

        # ----------------------------------
        # Final dataset profile
        # ----------------------------------

        profile = {
            "total_rows": int(total_rows),
            "total_columns": int(total_columns),
            "total_cells": int(dataframe.size),
            "memory_usage_mb": round(
                dataframe.memory_usage(deep=True).sum()
                / (1024 * 1024),
                4
            ),
            "columns": dataframe.columns.tolist(),
            "column_types": column_types,
            "numerical_columns": numerical_columns,
            "categorical_columns": categorical_columns,
            "datetime_columns": datetime_columns,
            "numerical_summary": numerical_summary,
            "categorical_summary": categorical_summary
        }

        return profile

    # What this module gives us: a structured Python dictionary containing dataset dimensions, column classifications, numerical statistics, categorical summaries, and memory usage. The Streamlit dashboard will later consume this output.