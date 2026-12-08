import pandas as pd
import pytest

from src.analysis.analysis_executor import AnalysisExecutor


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Employee": ["Amit", "Rahul", "Priya", "Neha"],
        "Salary": [30000, 45000, 50000, 35000],
        "Department": ["IT", "HR", "IT", "Finance"],
        "Sales": [100, 200, 300, 150],
    })


def make_instruction(operation, column=None, **kwargs):
    return {
        "operation": operation,
        "column": column,
        "group_by": None,
        "limit": None,
        "status": "success",
        **kwargs,
    }


def test_execute_mean(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("mean", "Salary"),
        sample_dataframe,
    )
    assert result["status"] == "success"
    assert result["result"] == 40000
    assert result["operation"] == "mean"


def test_execute_median(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("median", "Sales"),
        sample_dataframe,
    )
    assert result["result"] == 175


def test_execute_sum(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("sum", "Sales"),
        sample_dataframe,
    )
    assert result["result"] == 750


def test_execute_max(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("max", "Salary"),
        sample_dataframe,
    )
    assert result["result"] == 50000


def test_execute_min(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("min", "Sales"),
        sample_dataframe,
    )
    assert result["result"] == 100


def test_execute_count(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("count", "Employee"),
        sample_dataframe,
    )
    assert result["result"] == 4


def test_count_excludes_missing_values(sample_dataframe):
    sample_dataframe.loc[0, "Employee"] = None

    result = AnalysisExecutor.execute(
        make_instruction("count", "Employee"),
        sample_dataframe,
    )
    assert result["result"] == 3


def test_execute_top_n(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("top_n", "Salary", limit=2),
        sample_dataframe,
    )

    assert result["status"] == "success"
    assert isinstance(result["result"], pd.DataFrame)
    assert result["result"]["Salary"].tolist() == [50000, 45000]


def test_top_n_does_not_exceed_dataset_size(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("top_n", "Salary", limit=10),
        sample_dataframe,
    )
    assert len(result["result"]) == 4


def test_execute_group_count(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction(
            "group_count",
            group_by="Department",
        ),
        sample_dataframe,
    )

    assert result["status"] == "success"
    assert isinstance(result["result"], pd.DataFrame)

    counts = dict(zip(
        result["result"]["Department"],
        result["result"]["count"],
    ))
    assert counts == {"IT": 2, "HR": 1, "Finance": 1}


def test_group_count_includes_missing_values(sample_dataframe):
    sample_dataframe.loc[0, "Department"] = None

    result = AnalysisExecutor.execute(
        make_instruction("group_count", group_by="Department"),
        sample_dataframe,
    )

    assert result["status"] == "success"
    assert result["result"]["count"].sum() == 4


def test_unknown_column(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("mean", "Revenue"),
        sample_dataframe,
    )
    assert result["status"] == "error"
    assert result["result"] is None


def test_non_numeric_column_for_mean(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("mean", "Employee"),
        sample_dataframe,
    )
    assert result["status"] == "error"


def test_non_numeric_column_for_sum(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("sum", "Department"),
        sample_dataframe,
    )
    assert result["status"] == "error"


def test_invalid_group_column(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("group_count", group_by="Region"),
        sample_dataframe,
    )
    assert result["status"] == "error"


def test_invalid_top_n_limit(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("top_n", "Salary", limit=0),
        sample_dataframe,
    )
    assert result["status"] == "error"


def test_non_integer_top_n_limit(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("top_n", "Salary", limit=2.5),
        sample_dataframe,
    )
    assert result["status"] == "error"


def test_unsupported_operation(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("delete", "Salary"),
        sample_dataframe,
    )
    assert result["status"] == "error"


def test_uninterpreted_instruction_is_not_executed(sample_dataframe):
    instruction = make_instruction("mean", "Salary")
    instruction["status"] = "unsupported"

    result = AnalysisExecutor.execute(instruction, sample_dataframe)

    assert result["status"] == "error"
    assert result["result"] is None


def test_invalid_dataframe():
    with pytest.raises(TypeError):
        AnalysisExecutor.execute(
            make_instruction("mean", "Salary"),
            "invalid",
        )


def test_empty_dataframe():
    with pytest.raises(ValueError):
        AnalysisExecutor.execute(
            make_instruction("mean", "Salary"),
            pd.DataFrame(),
        )


def test_invalid_instruction_type(sample_dataframe):
    with pytest.raises(TypeError):
        AnalysisExecutor.execute("invalid", sample_dataframe)


def test_all_missing_numeric_column(sample_dataframe):
    sample_dataframe["Salary"] = float("nan")

    result = AnalysisExecutor.execute(
        make_instruction("mean", "Salary"),
        sample_dataframe,
    )

    assert result["status"] == "error"
    assert result["result"] is None


def test_original_dataframe_is_not_modified(sample_dataframe):
    original = sample_dataframe.copy(deep=True)

    AnalysisExecutor.execute(
        make_instruction("top_n", "Salary", limit=2),
        sample_dataframe,
    )

    pd.testing.assert_frame_equal(sample_dataframe, original)


def test_max_returns_matching_records(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("max", "Salary"),
        sample_dataframe,
    )
    assert result["status"] == "success"
    assert result["result"] == 50000
    matched = result["matched_records"]
    assert isinstance(matched, pd.DataFrame)
    assert matched.iloc[0]["Employee"] == "Priya"
    assert matched.iloc[0]["Salary"] == 50000


def test_min_returns_matching_records(sample_dataframe):
    result = AnalysisExecutor.execute(
        make_instruction("min", "Salary"),
        sample_dataframe,
    )
    assert result["status"] == "success"
    assert result["result"] == 30000
    matched = result["matched_records"]
    assert matched.iloc[0]["Employee"] == "Amit"


def test_max_returns_all_tied_records(sample_dataframe):
    sample_dataframe.loc[1, "Salary"] = 50000
    result = AnalysisExecutor.execute(
        make_instruction("max", "Salary"),
        sample_dataframe,
    )
    assert result["status"] == "success"
    assert len(result["matched_records"]) == 2