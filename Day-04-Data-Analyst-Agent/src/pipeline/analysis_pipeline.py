
import pandas as pd

from src.data.data_loader import DataLoader
from src.data.data_validator import DataValidator
from src.data.data_profiler import DataProfiler
from src.data.data_quality import DataQualityAnalyzer

from src.analysis.eda_engine import EDAEngine
from src.analysis.query_interpreter import QueryInterpreter
from src.analysis.analysis_executor import AnalysisExecutor

from src.visualization.visualization_engine import VisualizationEngine

from src.llm.insight_generator import InsightGenerator
from src.reporting.report_generator import ReportGenerator

class AnalysisPipeline:
    """
    Coordinates the complete dataset analysis workflow.

    Workflow:
        1. Validate uploaded file
        2. Load dataset
        3. Generate dataset profile
        4. Analyze data quality
        5. Perform exploratory data analysis
        6. Generate optional AI insights
        7. Build optional HTML report

    Natural-language queries and visualizations are exposed
    through separate methods.
    """

    def __init__(
        self,
        data_validator=None,
        data_loader=None,
        data_profiler=None,
        quality_analyzer=None,
        eda_engine=None,
        query_interpreter=None,
        analysis_executor=None,
        visualization_engine=None,
        insight_generator=None,
        report_generator=None,
    ):
        self.data_validator = (
            data_validator if data_validator is not None
            else DataValidator()
        )
        self.data_loader = (
            data_loader if data_loader is not None
            else DataLoader()
        )
        self.data_profiler = (
            data_profiler if data_profiler is not None
            else DataProfiler()
        )
        self.quality_analyzer = (
            quality_analyzer if quality_analyzer is not None
            else DataQualityAnalyzer()
        )
        self.eda_engine = (
            eda_engine if eda_engine is not None
            else EDAEngine()
        )
        self.query_interpreter = (
            query_interpreter if query_interpreter is not None
            else QueryInterpreter()
        )
        self.analysis_executor = (
            analysis_executor if analysis_executor is not None
            else AnalysisExecutor()
        )
        self.visualization_engine = (
            visualization_engine if visualization_engine is not None
            else VisualizationEngine()
        )
        self.insight_generator = (
            insight_generator if insight_generator is not None
            else InsightGenerator()
        )
        self.report_generator = (
            report_generator if report_generator is not None
            else ReportGenerator()
        )

    def analyze(
        self,
        file,
        generate_insights=True,
        generate_report=True,
        report_path=None,
    ):
        """
        Run the complete analysis workflow.

        Args:
            file: File path or uploaded binary file.
            generate_insights: Whether to request AI explanations.
            generate_report: Whether to build an HTML report.
            report_path: Optional destination for saving the HTML report.

        Returns:
            dict: Dataset and analysis results.
        """

        if not isinstance(generate_insights, bool):
            raise TypeError("generate_insights must be a boolean.")

        if not isinstance(generate_report, bool):
            raise TypeError("generate_report must be a boolean.")

        if report_path is not None and not generate_report:
            raise ValueError(
                "generate_report must be True when report_path is provided."
            )

        # 1. Validate the uploaded file.
        self.data_validator.validate_file(file)

        # 2. Load the dataset.
        dataframe = self.data_loader.load_dataset(file)

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("DataLoader must return a Pandas DataFrame.")

        # 3. Generate dataset profile.
        profile = self.data_profiler.profile(dataframe)

        # 4. Analyze data quality.
        quality = self.quality_analyzer.analyze(dataframe)

        # 5. Perform exploratory data analysis.
        eda = self.eda_engine.analyze(dataframe)

        # 6. Generate optional AI insights.
        insights = None

        if generate_insights:
            insights = self.insight_generator.generate(
                profile=profile,
                quality=quality,
                eda=eda,
            )

        # 7. Build an optional HTML report.
        report_html = None
        saved_report_path = None

        if generate_report:
            report_html = self.report_generator.build_html(
                profile=profile,
                quality=quality,
                eda=eda,
                insights=insights,
            )

            if report_path is not None:
                saved_report_path = self.report_generator.save_report(
                    report_html,
                    report_path,
                )

        return {
            "status": "success",
            "dataframe": dataframe,
            "profile": profile,
            "quality": quality,
            "eda": eda,
            "insights": insights,
            "report_html": report_html,
            "report_path": saved_report_path,
        }

    def run_query(self, query, dataframe):
        """
        Interpret and safely execute a natural-language query.

        Args:
            query: User's natural-language question.
            dataframe: Dataset to query.

        Returns:
            dict: Interpretation and execution results.
        """

        instructions = self.query_interpreter.interpret(
            query,
            dataframe,
        )

        execution = self.analysis_executor.execute(
            instructions,
            dataframe,
        )

        return {
            "instructions": instructions,
            "execution": execution,
        }

    def create_visualization(self, chart_type, dataframe, **kwargs):
        """
        Generate a chart using the existing VisualizationEngine.

        Returns:
            Matplotlib Figure.
        """

        return self.visualization_engine.create_chart(
            chart_type,
            dataframe,
            **kwargs,
        )