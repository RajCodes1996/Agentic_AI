
from __future__ import annotations

from typing import Sequence

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from matplotlib.figure import Figure
from pandas.api.types import is_numeric_dtype

class VisualizationEngine:
    """
    Generate reusable visualizations from Pandas DataFrames.

    Supported charts:
        1. Histogram
        2. Bar Chart
        3. Box Plot
        4. Correlation Heatmap
        5. Scatter Plot

    All methods return Matplotlib Figure objects.
    Figures are closed from pyplot after creation to prevent
    unnecessary memory usage. The returned Figure remains usable.
    """

    def __init__(
        self,
        figsize: tuple[int, int] = (10, 6),
        style: str = "whitegrid",
        palette: str = "deep",
    ) -> None:

        if (
            not isinstance(figsize, tuple)
            or len(figsize) != 2
            or any(
                not isinstance(value, (int, float))
                or isinstance(value, bool)
                or value <= 0
                for value in figsize
            )
        ):
            raise ValueError("figsize must contain two positive numbers.")

        if not isinstance(style, str) or not style.strip():
            raise ValueError("style must be a non-empty string.")

        if not isinstance(palette, str) or not palette.strip():
            raise ValueError("palette must be a non-empty string.")

        self.figsize = figsize
        self.style = style
        self.palette = palette

    # --------------------------------------------------
    # VALIDATION HELPERS
    # --------------------------------------------------

    @staticmethod
    def _validate_dataframe(df: pd.DataFrame) -> None:

        if not isinstance(df, pd.DataFrame):
            raise TypeError("Input must be a Pandas DataFrame.")

        if df.empty:
            raise ValueError("Cannot generate charts from an empty DataFrame.")

        if not df.columns.is_unique:
            raise ValueError("DataFrame contains duplicate column names.")

    @staticmethod
    def _validate_column(df: pd.DataFrame, column: str) -> None:

        if not isinstance(column, str) or not column.strip():
            raise ValueError("Column name must be a non-empty string.")

        if column not in df.columns:
            raise ValueError(f"Column '{column}' does not exist in the dataset.")

    def _get_numeric_series(
        self,
        df: pd.DataFrame,
        column: str,
    ) -> pd.Series:

        self._validate_column(df, column)

        if not is_numeric_dtype(df[column]):
            raise TypeError(
                f"Column '{column}' must contain numerical data."
            )

        series = df[column].replace(
            [np.inf, -np.inf], np.nan
        ).dropna()

        if series.empty:
            raise ValueError(
                f"Column '{column}' has no valid numerical values."
            )

        return series

    def _get_categorical_series(
        self,
        df: pd.DataFrame,
        column: str,
    ) -> pd.Series:

        self._validate_column(df, column)

        if is_numeric_dtype(df[column]):
            raise TypeError(
                f"Column '{column}' must contain categorical data."
            )

        series = df[column].dropna()

        if series.empty:
            raise ValueError(
                f"Column '{column}' has no valid categorical values."
            )

        return series

    # --------------------------------------------------
    # 1. HISTOGRAM
    # --------------------------------------------------

    def generate_histogram(
        self,
        df: pd.DataFrame,
        column: str,
        bins: int = 30,
    ) -> Figure:

        self._validate_dataframe(df)

        if (
            not isinstance(bins, int)
            or isinstance(bins, bool)
            or bins <= 0
        ):
            raise ValueError("bins must be a positive integer.")

        series = self._get_numeric_series(df, column)

        fig, ax = plt.subplots(figsize=self.figsize)

        try:
            with sns.axes_style(self.style):

                sns.histplot(
                    x=series,
                    bins=bins,
                    kde=len(series) > 1,
                    color=sns.color_palette(self.palette)[0],
                    ax=ax,
                )

                ax.set_title(
                    f"Distribution of {column}",
                    fontsize=15,
                    fontweight="bold",
                )

                ax.set_xlabel(column)
                ax.set_ylabel("Frequency")

                fig.tight_layout()

            return fig

        finally:
            plt.close(fig)

    # --------------------------------------------------
    # 2. BAR CHART
    # --------------------------------------------------

    def generate_bar_chart(
        self,
        df: pd.DataFrame,
        column: str,
        top_n: int = 10,
    ) -> Figure:

        self._validate_dataframe(df)

        if (
            not isinstance(top_n, int)
            or isinstance(top_n, bool)
            or top_n <= 0
        ):
            raise ValueError("top_n must be a positive integer.")

        series = self._get_categorical_series(df, column)

        counts = series.value_counts().head(top_n)

        fig, ax = plt.subplots(figsize=self.figsize)

        try:
            with sns.axes_style(self.style):

                sns.barplot(
                    x=counts.index.astype(str),
                    y=counts.values,
                    hue=counts.index.astype(str),
                    legend=False,
                    palette=self.palette,
                    ax=ax,
                )

                ax.set_title(
                    f"Top {min(top_n, len(counts))} Categories in {column}",
                    fontsize=15,
                    fontweight="bold",
                )

                ax.set_xlabel(column)
                ax.set_ylabel("Count")

                ax.tick_params(axis="x", rotation=45)

                fig.tight_layout()

            return fig

        finally:
            plt.close(fig)

    # --------------------------------------------------
    # 3. BOX PLOT
    # --------------------------------------------------

    def generate_box_plot(
        self,
        df: pd.DataFrame,
        column: str,
    ) -> Figure:

        self._validate_dataframe(df)

        series = self._get_numeric_series(df, column)

        fig, ax = plt.subplots(figsize=self.figsize)

        try:
            with sns.axes_style(self.style):

                sns.boxplot(
                    y=series,
                    color=sns.color_palette(self.palette)[0],
                    ax=ax,
                )

                ax.set_title(
                    f"Box Plot of {column}",
                    fontsize=15,
                    fontweight="bold",
                )

                ax.set_xlabel("")
                ax.set_ylabel(column)

                fig.tight_layout()

            return fig

        finally:
            plt.close(fig)

    # --------------------------------------------------
    # 4. CORRELATION HEATMAP
    # --------------------------------------------------

    def generate_correlation_heatmap(
        self,
        df: pd.DataFrame,
        columns: Sequence[str] | None = None,
    ) -> Figure:

        self._validate_dataframe(df)

        if columns is None:
            selected_columns = [
                column
                for column in df.columns
                if is_numeric_dtype(df[column])
            ]

        else:
            if isinstance(columns, str):
                raise TypeError(
                    "columns must be a sequence of column names, not a string."
                )

            selected_columns = list(columns)

            if not selected_columns:
                raise ValueError("At least two numerical columns are required.")

            if len(selected_columns) != len(set(selected_columns)):
                raise ValueError("Duplicate columns are not allowed.")

            for column in selected_columns:
                self._validate_column(df, column)

            non_numeric = [
                column
                for column in selected_columns
                if not is_numeric_dtype(df[column])
            ]

            if non_numeric:
                raise TypeError(
                    f"These columns must be numerical: {non_numeric}"
                )

        if len(selected_columns) < 2:
            raise ValueError(
                "At least two numerical columns are required for correlation."
            )

        numeric_df = (
            df.loc[:, selected_columns]
            .replace([np.inf, -np.inf], np.nan)
            .dropna(axis=1, how="all")
        )

        if numeric_df.shape[1] < 2:
            raise ValueError(
                "At least two numerical columns with valid values are required."
            )

        correlation = numeric_df.corr()

        fig, ax = plt.subplots(figsize=self.figsize)

        try:
            with sns.axes_style(self.style):

                sns.heatmap(
                    correlation,
                    annot=True,
                    cmap="coolwarm",
                    fmt=".2f",
                    linewidths=0.5,
                    vmin=-1,
                    vmax=1,
                    center=0,
                    ax=ax,
                )

                ax.set_title(
                    "Correlation Heatmap",
                    fontsize=15,
                    fontweight="bold",
                )

                fig.tight_layout()

            return fig

        finally:
            plt.close(fig)

    # --------------------------------------------------
    # 5. SCATTER PLOT
    # --------------------------------------------------

    def generate_scatter_plot(
        self,
        df: pd.DataFrame,
        x_column: str,
        y_column: str,
    ) -> Figure:

        self._validate_dataframe(df)

        self._validate_column(df, x_column)
        self._validate_column(df, y_column)

        if x_column == y_column:
            raise ValueError("X and Y columns must be different.")

        if not is_numeric_dtype(df[x_column]):
            raise TypeError(
                f"X column '{x_column}' must contain numerical data."
            )

        if not is_numeric_dtype(df[y_column]):
            raise TypeError(
                f"Y column '{y_column}' must contain numerical data."
            )

        plot_df = (
            df.loc[:, [x_column, y_column]]
            .replace([np.inf, -np.inf], np.nan)
            .dropna()
            .copy()
        )

        if plot_df.empty:
            raise ValueError(
                "No valid observations are available for the scatter plot."
            )

        fig, ax = plt.subplots(figsize=self.figsize)

        try:
            with sns.axes_style(self.style):

                sns.scatterplot(
                    data=plot_df,
                    x=x_column,
                    y=y_column,
                    color=sns.color_palette(self.palette)[0],
                    alpha=0.7,
                    ax=ax,
                )

                ax.set_title(
                    f"{y_column} vs {x_column}",
                    fontsize=15,
                    fontweight="bold",
                )

                ax.set_xlabel(x_column)
                ax.set_ylabel(y_column)

                fig.tight_layout()

            return fig

        finally:
            plt.close(fig)

    # --------------------------------------------------
    # GENERIC CHART DISPATCHER
    # --------------------------------------------------

    def create_chart(
        self,
        chart_type: str,
        df: pd.DataFrame,
        **kwargs,
    ) -> Figure:

        if not isinstance(chart_type, str):
            raise TypeError("chart_type must be a string.")

        chart_type = chart_type.strip().lower().replace(" ", "_")

        chart_methods = {
            "histogram": self.generate_histogram,
            "bar": self.generate_bar_chart,
            "bar_chart": self.generate_bar_chart,
            "box": self.generate_box_plot,
            "box_plot": self.generate_box_plot,
            "heatmap": self.generate_correlation_heatmap,
            "correlation_heatmap": self.generate_correlation_heatmap,
            "scatter": self.generate_scatter_plot,
            "scatter_plot": self.generate_scatter_plot,
        }

        if chart_type not in chart_methods:
            raise ValueError(
                f"Unsupported chart type: '{chart_type}'. "
                f"Supported types: {list(chart_methods.keys())}"
            )

        return chart_methods[chart_type](df, **kwargs)