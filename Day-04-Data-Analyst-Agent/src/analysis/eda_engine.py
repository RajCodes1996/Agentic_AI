
import pandas as pd


class EDAEngine:
    """
    Performs Exploratory Data Analysis on a Pandas DataFrame.
    """

    @staticmethod
    def analyze(dataframe: pd.DataFrame) -> dict:

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a Pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Cannot perform EDA on an empty dataset.")

        # Identify numerical and categorical columns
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

        # 1. Numerical analysis
        numerical_analysis = {}

        for column in numerical_columns:
            series = dataframe[column]

            numerical_analysis[column] = {
                "mean": (
                    float(series.mean())
                    if pd.notna(series.mean()) else None
                ),
                "median": (
                    float(series.median())
                    if pd.notna(series.median()) else None
                ),
                "standard_deviation": (
                    float(series.std())
                    if pd.notna(series.std()) else None
                ),
                "minimum": (
                    float(series.min())
                    if pd.notna(series.min()) else None
                ),
                "maximum": (
                    float(series.max())
                    if pd.notna(series.max()) else None
                ),
                "skewness": (
                    float(series.skew())
                    if pd.notna(series.skew()) else None
                ),
                "unique_values": int(series.nunique())
            }

        # 2. Categorical analysis
        categorical_analysis = {}

        for column in categorical_columns:
            series = dataframe[column]
            frequencies = series.value_counts(
                dropna=False
            ).head(10)

            mode = series.mode(dropna=True)

            categorical_analysis[column] = {
                "unique_values": int(series.nunique()),
                "most_frequent": (
                    str(mode.iloc[0]) if not mode.empty else None
                ),
                "top_categories": {
                    str(category): int(count)
                    for category, count in frequencies.items()
                }
            }

        # 3. Correlation analysis
        correlation_analysis = {}

        if len(numerical_columns) >= 2:
            correlation_matrix = dataframe[
                numerical_columns
            ].corr()

            correlation_analysis = {
                column: {
                    other_column: (
                        float(value) if pd.notna(value) else None
                    )
                    for other_column, value in correlations.items()
                }
                for column, correlations in correlation_matrix.iterrows()
            }

        # 4. Automatic observations
        insights = []

        for column, statistics in numerical_analysis.items():

            if statistics["skewness"] is not None:
                if statistics["skewness"] > 1:
                    insights.append(
                        f"{column} has a positively skewed distribution."
                    )
                elif statistics["skewness"] < -1:
                    insights.append(
                        f"{column} has a negatively skewed distribution."
                    )

        # Identify strongly correlated feature pairs
        if correlation_analysis:
            for index, column in enumerate(numerical_columns):
                for other_column in numerical_columns[index + 1:]:

                    correlation = correlation_analysis[
                        column
                    ][other_column]

                    if (
                        correlation is not None
                        and abs(correlation) >= 0.8
                    ):
                        insights.append(
                            f"{column} and {other_column} have a "
                            f"strong {'positive' if correlation > 0 else 'negative'} "
                            f"correlation ({correlation:.2f})."
                        )

        # Final EDA report
        return {
            "total_rows": int(dataframe.shape[0]),
            "total_columns": int(dataframe.shape[1]),
            "numerical_columns": numerical_columns,
            "categorical_columns": categorical_columns,
            "numerical_analysis": numerical_analysis,
            "categorical_analysis": categorical_analysis,
            "correlation_analysis": correlation_analysis,
            "insights": insights
        }