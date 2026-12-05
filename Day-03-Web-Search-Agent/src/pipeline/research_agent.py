from dataclasses import dataclass, field

from src.pipeline.search_pipeline import SearchPipeline
from src.synthesis.synthesizer import (
    ResearchSynthesizer,
    ResearchSynthesisError,
)


class ResearchAgentError(Exception):
    """Raised when the research agent cannot complete a task."""


@dataclass(frozen=True)
class ResearchAgentResult:
    """Complete output produced by the research agent."""

    query: str
    report: str
    research_results: list
    citation_validation: object
    rejected_sources: list = field(default_factory=list)


class ResearchAgent:
    """
    Orchestrates web search, webpage extraction
    and evidence-based report generation.
    """

    def __init__(
        self,
        search_pipeline=None,
        synthesizer=None,
    ):
        self.search_pipeline = (
            search_pipeline
            if search_pipeline is not None
            else SearchPipeline()
        )

        self.synthesizer = (
            synthesizer
            if synthesizer is not None
            else ResearchSynthesizer()
        )

    def research(
        self,
        query: str,
        max_results: int = 5,
        on_progress=None,
        on_token=None,
    ) -> ResearchAgentResult:
        """
        Run the full research workflow.

        on_progress(stage, message): stage is "search", "analyze",
            "validate" or "done".
        on_token(piece): receives report text as it is generated.
        """

        if not isinstance(query, str) or not query.strip():
            raise ResearchAgentError(
                "Research query cannot be empty."
            )

        if (
            isinstance(max_results, bool)
            or not isinstance(max_results, int)
            or not 1 <= max_results <= 20
        ):
            raise ResearchAgentError(
                "max_results must be an integer between 1 and 20."
            )

        def notify(stage, message):
            if on_progress is not None:
                on_progress(stage, message)

        try:
            # Stage 1: Search the web and extract webpage content.
            notify("search", "Searching the web and extracting pages...")

            research_results = self.search_pipeline.run(
                query=query.strip(),
                max_results=max_results,
            )

            if not research_results:
                raise ResearchAgentError(
                    "No research results were found."
                )

            # Stage 2: Generate the research report.
            notify(
                "analyze",
                f"Analyzing {len(research_results)} pages with the AI model...",
            )

            synth_kwargs = {}

            if on_token is not None:
                synth_kwargs["on_token"] = on_token

            if on_progress is not None:
                synth_kwargs["on_stage"] = lambda stage: notify(
                    stage, "Validating citations..."
                )

            report = self.synthesizer.synthesize(
                query=query.strip(),
                research_results=research_results,
                **synth_kwargs,
            )

            # Use the filtered sources so [Source N] numbering in the
            # report matches the source list shown to the user.
            sources = getattr(self.synthesizer, "last_sources", None)

            if not isinstance(sources, list) or not sources:
                sources = research_results

            rejected = getattr(self.synthesizer, "rejected_sources", None)

            if not isinstance(rejected, list):
                rejected = []

            notify(
                "done",
                f"Report ready: {len(sources)} sources used, "
                f"{len(rejected)} excluded.",
            )

            return ResearchAgentResult(
                query=query.strip(),
                report=report,
                research_results=sources,
                citation_validation=self.synthesizer.last_validation,
                rejected_sources=rejected,
            )

        except ResearchAgentError:
            raise

        except ResearchSynthesisError as error:
            raise ResearchAgentError(
                f"Research report generation failed: {error}"
            ) from error

        except Exception as error:
            raise ResearchAgentError(
                f"The research workflow could not be completed: {error}"
            ) from error