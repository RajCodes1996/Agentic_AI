
import matplotlib.pyplot as plt
import pandas as pd
import pytest

from matplotlib.figure import Figure

from src.visualization.visualization_engine import VisualizationEngine

@pytest.fixture
def engine():
    return VisualizationEngine()

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Age": [22, 25, 30, 35, 40, 45],
        "Salary": [25000, 30000, 45000, 50000, 60000, 75000],
        "Department": [
            "IT", "HR", "IT", "Finance", "HR", "IT"
        ],
        "Experience": [1, 3, 5, 7, 10, 12],
    })

# --------------------------------------------------
# HISTOGRAM TESTS
# --------------------------------------------------

def test_generate_histogram(engine, sample_df):
    fig = engine.generate_histogram(sample_df, "Age")

    assert isinstance(fig, Figure)
    assert len(fig.axes) == 1

def test_histogram_invalid_column(engine, sample_df):
    with pytest.raises(ValueError):
        engine.generate_histogram(sample_df, "Unknown")

def test_histogram_non_numeric_column(engine, sample_df):
    with pytest.raises(TypeError):
        engine.generate_histogram(sample_df, "Department")

def test_histogram_invalid_bins(engine, sample_df):
    with pytest.raises(ValueError):
        engine.generate_histogram(sample_df, "Age", bins=0)

# --------------------------------------------------
# BAR CHART TESTS
# --------------------------------------------------

def test_generate_bar_chart(engine, sample_df):
    fig = engine.generate_bar_chart(
        sample_df, "Department"
    )

    assert isinstance(fig, Figure)
    assert len(fig.axes) == 1

def test_bar_chart_invalid_column(engine, sample_df):
    with pytest.raises(ValueError):
        engine.generate_bar_chart(sample_df, "Unknown")

def test_bar_chart_non_categorical_column(engine, sample_df):
    with pytest.raises(TypeError):
        engine.generate_bar_chart(sample_df, "Age")

def test_bar_chart_invalid_top_n(engine, sample_df):
    with pytest.raises(ValueError):
        engine.generate_bar_chart(
            sample_df, "Department", top_n=0
        )

# --------------------------------------------------
# BOX PLOT TESTS
# --------------------------------------------------

def test_generate_box_plot(engine, sample_df):
    fig = engine.generate_box_plot(sample_df, "Salary")

    assert isinstance(fig, Figure)
    assert len(fig.axes) == 1

def test_box_plot_non_numeric_column(engine, sample_df):
    with pytest.raises(TypeError):
        engine.generate_box_plot(
            sample_df, "Department"
        )

# --------------------------------------------------
# CORRELATION HEATMAP TESTS
# --------------------------------------------------

def test_generate_correlation_heatmap(engine, sample_df):
    fig = engine.generate_correlation_heatmap(sample_df)

    assert isinstance(fig, Figure)

    # One main heatmap axis and one colorbar axis
    assert len(fig.axes) == 2

    assert fig.axes[0].get_title() == "Correlation Heatmap"

def test_heatmap_with_selected_columns(engine, sample_df):
    fig = engine.generate_correlation_heatmap(
        sample_df,
        columns=["Age", "Salary"],
    )

    assert isinstance(fig, Figure)

def test_heatmap_requires_two_numeric_columns(engine, sample_df):
    with pytest.raises(ValueError):
        engine.generate_correlation_heatmap(
            sample_df,
            columns=["Age"],
        )

def test_heatmap_rejects_non_numeric_column(engine, sample_df):
    with pytest.raises(TypeError):
        engine.generate_correlation_heatmap(
            sample_df,
            columns=["Age", "Department"],
        )

# --------------------------------------------------
# SCATTER PLOT TESTS
# --------------------------------------------------

def test_generate_scatter_plot(engine, sample_df):
    fig = engine.generate_scatter_plot(
        sample_df,
        "Age",
        "Salary",
    )

    assert isinstance(fig, Figure)
    assert len(fig.axes) == 1

def test_scatter_plot_same_columns(engine, sample_df):
    with pytest.raises(ValueError):
        engine.generate_scatter_plot(
            sample_df,
            "Age",
            "Age",
        )

def test_scatter_plot_non_numeric_column(engine, sample_df):
    with pytest.raises(TypeError):
        engine.generate_scatter_plot(
            sample_df,
            "Age",
            "Department",
        )

# --------------------------------------------------
# GENERAL VALIDATION TESTS
# --------------------------------------------------

def test_empty_dataframe(engine):
    df = pd.DataFrame()

    with pytest.raises(ValueError):
        engine.generate_histogram(df, "Age")

def test_invalid_dataframe(engine):
    with pytest.raises(TypeError):
        engine.generate_histogram(
            ["not", "a", "dataframe"],
            "Age",
        )

def test_missing_values_handling(engine):
    df = pd.DataFrame({
        "Age": [20, 25, None, 35, 40],
        "Salary": [20000, 30000, 40000, None, 50000],
    })

    fig = engine.generate_scatter_plot(
        df, "Age", "Salary"
    )

    assert isinstance(fig, Figure)

def test_all_missing_numerical_column(engine):
    df = pd.DataFrame({
    "Age": pd.Series([None, None, None], dtype="float64"),
})

    with pytest.raises(ValueError):
        engine.generate_histogram(df, "Age")

def test_original_dataframe_is_not_modified(engine, sample_df):
    original = sample_df.copy(deep=True)

    engine.generate_histogram(sample_df, "Age")
    engine.generate_bar_chart(sample_df, "Department")
    engine.generate_box_plot(sample_df, "Salary")
    engine.generate_correlation_heatmap(sample_df)
    engine.generate_scatter_plot(
        sample_df, "Age", "Salary"
    )

    pd.testing.assert_frame_equal(sample_df, original)

# --------------------------------------------------
# DISPATCHER TESTS
# --------------------------------------------------

def test_chart_dispatcher(engine, sample_df):
    fig = engine.create_chart(
        "histogram",
        sample_df,
        column="Age",
    )

    assert isinstance(fig, Figure)

def test_chart_dispatcher_invalid_type(engine, sample_df):
    with pytest.raises(ValueError):
        engine.create_chart(
            "pie",
            sample_df,
        )

# --------------------------------------------------
# MEMORY MANAGEMENT TEST
# --------------------------------------------------

def test_figures_are_closed_after_generation(engine, sample_df):
    existing_figures = set(plt.get_fignums())

    fig = engine.generate_histogram(sample_df, "Age")

    assert isinstance(fig, Figure)
    assert len(fig.axes) == 1

    current_figures = set(plt.get_fignums())

    assert current_figures == existing_figures