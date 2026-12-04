
from dataclasses import dataclass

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
    ) -> ResearchAgentResult:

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

        try:
            # Stage 1: Search the web and extract webpage content.
            research_results = self.search_pipeline.run(
                query=query.strip(),
                max_results=max_results,
            )

            if not research_results:
                raise ResearchAgentError(
                    "No research results were found."
                )

            # Stage 2: Generate the research report.
            report = self.synthesizer.synthesize(
                query=query.strip(),
                research_results=research_results,
            )

            return ResearchAgentResult(
                query=query.strip(),
                report=report,
                research_results=research_results,
                citation_validation=self.synthesizer.last_validation,
            )

        except ResearchAgentError:
            raise

        except ResearchSynthesisError as error:
            raise ResearchAgentError(
                "Research report generation failed."
            ) from error

        except Exception as error:
            raise ResearchAgentError(
                "The research workflow could not be completed."
            ) from error
