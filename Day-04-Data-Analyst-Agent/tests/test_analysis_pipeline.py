
import pandas as pd
import pytest
from matplotlib.figure import Figure

from src.pipeline.analysis_pipeline import AnalysisPipeline

class FakeInsightGenerator:
    def generate(self, profile, quality, eda):
        return {
            "status": "success",
            "generated_insights": "The dataset contains 5 records.",
            "provider": "groq",
            "fallback_used": False,
            "observations": {
                "eda_insights": eda["insights"],
                "quality_warnings": quality["warnings"],
                "quality_status": quality["quality_status"],
            },
        }

@pytest.fixture
def sample_csv(tmp_path):
    dataframe = pd.DataFrame({
        "Sales": [100, 200, 300, 400, 500],
        "Profit": [10, 20, 30, 40, 50],
        "Region": ["North", "South", "North", "East", "South"],
    })

    path = tmp_path / "sample.csv"
    dataframe.to_csv(path, index=False)

    return path

@pytest.fixture
def pipeline():
    return AnalysisPipeline(
        insight_generator=FakeInsightGenerator()
    )

def test_pipeline_completes_analysis(pipeline, sample_csv):
    result = pipeline.analyze(sample_csv)

    assert result["status"] == "success"
    assert isinstance(result["dataframe"], pd.DataFrame)
    assert result["profile"]["total_rows"] == 5
    assert result["profile"]["total_columns"] == 3
    assert "quality_status" in result["quality"]
    assert "numerical_analysis" in result["eda"]

def test_pipeline_generates_ai_insights(pipeline, sample_csv):
    result = pipeline.analyze(sample_csv)

    assert result["insights"]["status"] == "success"
    assert "5 records" in result["insights"]["generated_insights"]

def test_pipeline_generates_html_report(pipeline, sample_csv):
    result = pipeline.analyze(sample_csv)

    assert isinstance(result["report_html"], str)
    assert "<!DOCTYPE html>" in result["report_html"]
    assert "Dataset Overview" in result["report_html"]

def test_pipeline_saves_report(pipeline, sample_csv, tmp_path):
    report_path = tmp_path / "reports" / "analysis.html"

    result = pipeline.analyze(
        sample_csv,
        report_path=report_path,
    )

    assert result["report_path"] == report_path
    assert report_path.exists()
    assert report_path.read_text(encoding="utf-8").startswith(
        "<!DOCTYPE html>"
    )

def test_pipeline_works_without_ai(pipeline, sample_csv):
    result = pipeline.analyze(
        sample_csv,
        generate_insights=False,
    )

    assert result["status"] == "success"
    assert result["insights"] is None
    assert result["report_html"] is not None

def test_pipeline_works_without_report(pipeline, sample_csv):
    result = pipeline.analyze(
        sample_csv,
        generate_report=False,
    )

    assert result["status"] == "success"
    assert result["report_html"] is None
    assert result["report_path"] is None

def test_pipeline_supports_natural_language_queries(
    pipeline, sample_csv
):
    result = pipeline.analyze(
        sample_csv,
        generate_insights=False,
        generate_report=False,
    )

    query_result = pipeline.run_query(
        "What is the average Sales?",
        result["dataframe"],
    )

    assert query_result["instructions"]["status"] == "success"
    assert query_result["execution"]["status"] == "success"
    assert query_result["execution"]["result"] == 300

def test_pipeline_generates_visualizations(pipeline, sample_csv):
    result = pipeline.analyze(
        sample_csv,
        generate_insights=False,
        generate_report=False,
    )

    figure = pipeline.create_visualization(
        "histogram",
        result["dataframe"],
        column="Sales",
    )

    assert isinstance(figure, Figure)

def test_pipeline_rejects_invalid_insights_option(
    pipeline, sample_csv
):
    with pytest.raises(TypeError, match="generate_insights"):
        pipeline.analyze(
            sample_csv,
            generate_insights="yes",
        )

def test_pipeline_rejects_invalid_report_option(
    pipeline, sample_csv
):
    with pytest.raises(TypeError, match="generate_report"):
        pipeline.analyze(
            sample_csv,
            generate_report="yes",
        )

def test_pipeline_requires_report_generation_for_saving(
    pipeline, sample_csv, tmp_path
):
    with pytest.raises(ValueError, match="generate_report"):
        pipeline.analyze(
            sample_csv,
            generate_report=False,
            report_path=tmp_path / "report.html",
        )

def test_pipeline_rejects_invalid_file(pipeline, tmp_path):
    invalid_file = tmp_path / "dataset.txt"
    invalid_file.write_text("invalid", encoding="utf-8")

    from src.data.data_validator import DataValidationError

    with pytest.raises(DataValidationError):
        pipeline.analyze(invalid_file)