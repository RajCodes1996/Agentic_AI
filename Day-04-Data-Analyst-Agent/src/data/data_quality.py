
import pandas as pd


class DataQualityAnalyzer:
    """
    Analyzes a DataFrame and identifies common data-quality issues.
    """

    @staticmethod
    def analyze(
        dataframe: pd.DataFrame,
        high_cardinality_threshold: float = 0.5
    ) -> dict:

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a Pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Cannot analyze an empty dataset.")

        if not 0 < high_cardinality_threshold <= 1:
            raise ValueError(
                "High cardinality threshold must be between 0 and 1."
            )

        total_rows, total_columns = dataframe.shape

        # 1. Missing values analysis
        missing_values = {}

        for column in dataframe.columns:
            missing_count = int(dataframe[column].isna().sum())

            if missing_count > 0:
                missing_values[column] = {
                    "missing_count": missing_count,
                    "missing_percentage": round(
                        (missing_count / total_rows) * 100, 2
                    )
                }

        # 2. Duplicate rows
        duplicate_count = int(dataframe.duplicated().sum())

        # 3. Constant columns
        constant_columns = [
            column
            for column in dataframe.columns
            if dataframe[column].nunique(dropna=False) <= 1
        ]

        # 4. High-cardinality columns
        high_cardinality_columns = {}

        for column in dataframe.columns:
            unique_count = int(dataframe[column].nunique())
            unique_ratio = unique_count / total_rows

            if (
                unique_ratio >= high_cardinality_threshold
                and unique_count > 1
            ):
                high_cardinality_columns[column] = {
                    "unique_values": unique_count,
                    "unique_ratio": round(unique_ratio, 4)
                }

        # 5. Generate warnings
        warnings = []

        if missing_values:
            warnings.append(
                "Missing values detected. Consider an appropriate "
                "imputation or removal strategy."
            )

        if duplicate_count > 0:
            warnings.append(
                f"{duplicate_count} duplicate rows detected."
            )

        if constant_columns:
            warnings.append(
                "Constant columns detected: "
                + ", ".join(map(str, constant_columns))
            )

        if high_cardinality_columns:
            warnings.append(
                "High-cardinality columns detected. "
                "Review whether they represent identifiers or useful features."
            )

        # Final report
        return {
            "total_rows": int(total_rows),
            "total_columns": int(total_columns),
            "missing_values": missing_values,
            "total_missing_values": sum(
                item["missing_count"]
                for item in missing_values.values()
            ),
            "duplicate_rows": duplicate_count,
            "constant_columns": constant_columns,
            "high_cardinality_columns": high_cardinality_columns,
            "warnings": warnings,
            "quality_status": (
                "Issues Found" if warnings else "Good"
            )
        }
