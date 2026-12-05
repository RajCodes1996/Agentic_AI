import re

from src.synthesis.context_builder import ResearchContextBuilder
from src.synthesis.llm_client import LLMClient
from src.synthesis.citation_validator import CitationValidator
from src.synthesis.source_filter import SourceQualityFilter


class ResearchSynthesisError(Exception):
    """Raised when research synthesis cannot be completed."""


class ResearchSynthesizer:
    """Generates and validates evidence-based research reports."""

    # Kept short on purpose: every prompt token costs time on a CPU.
    SYSTEM_INSTRUCTION = """Use ONLY the sources below.
Write "# Executive Summary" (2 sentences), then "# Key Findings" (3-5 bullets).
Every sentence MUST end with a source tag. Example:
- Transformers cut training cost. [Source 1]
If the sources lack the answer, say so. Maximum 150 words."""

    def __init__(
        self,
        llm_client=None,
        context_builder=None,
        citation_validator=None,
    ):
        self.llm_client = (
            llm_client if llm_client is not None else LLMClient()
        )

        self.context_builder = (
            context_builder
            if context_builder is not None
            else ResearchContextBuilder()
        )

        self.citation_validator = (
            citation_validator
            if citation_validator is not None
            else CitationValidator()
        )

        self.last_validation = None
        self.last_sources = []
        self.rejected_sources = []

    @staticmethod
    def _get_usable_sources(research_results):
        return [
            result
            for result in research_results
            if isinstance(getattr(result, "content", None), str)
            and result.content.strip()
        ]

    @staticmethod
    def _remove_generated_sources_section(report):
        pattern = (
            r"(?ims)^#{1,6}\s+Sources\s*$"
            r".*?"
            r"(?=^#{1,6}\s+|\Z)"
        )
        return re.sub(pattern, "", report).strip()

    @staticmethod
    def _build_sources_section(sources, rejected=()):
        lines = ["## Sources", ""]

        for index, source in enumerate(sources, start=1):
            title = getattr(source, "title", None) or "Untitled source"
            url = getattr(source, "url", None)

            if url:
                lines.append(
                    f"{index}. [Source {index}] [{title}]({url})"
                )
            else:
                lines.append(
                    f"{index}. [Source {index}] {title} "
                    "(URL unavailable)"
                )

        if rejected:
            lines.extend(["", "Excluded as low quality:"])

            for source, reason in rejected:
                title = getattr(source, "title", None) or "Untitled source"
                lines.append(f"- {title} ({reason})")

        return "\n".join(lines)

    @staticmethod
    def _build_validation_section(validation):
        lines = ["## Citation Validation", ""]

        if validation.is_valid:
            lines.append(
                "All recognized citations refer to available sources."
            )
            lines.append(
                "This check does not establish whether a source "
                "actually supports its associated claim."
            )
        else:
            lines.append("Citation warnings detected:")

            for issue in validation.issues:
                lines.append(f"- {issue}")

        return "\n".join(lines)

    def synthesize(
        self,
        query: str,
        research_results: list,
        on_token=None,
        on_stage=None,
    ) -> str:
        """
        Generate the report.

        on_token(piece): called with each new piece of generated text.
        on_stage(name):  called with "validate" before citation checking.
        """

        self.last_validation = None
        self.last_sources = []
        self.rejected_sources = []

        if not isinstance(query, str) or not query.strip():
            raise ResearchSynthesisError(
                "Research query cannot be empty."
            )

        if not isinstance(research_results, list):
            raise ResearchSynthesisError(
                "Research results must be provided as a list."
            )

        if not research_results:
            raise ResearchSynthesisError(
                "No research sources are available."
            )

        non_empty = self._get_usable_sources(research_results)

        if not non_empty:
            raise ResearchSynthesisError(
                "No usable research content is available."
            )

        # Drop blocked, placeholder and too-short pages.
        usable_sources, rejected = SourceQualityFilter.filter(non_empty)

        if not usable_sources:
            reasons = "; ".join(reason for _, reason in rejected)
            raise ResearchSynthesisError(
                f"All sources were low quality ({reasons})."
            )

        self.last_sources = usable_sources
        self.rejected_sources = rejected

        context = self.context_builder.build(
            usable_sources,
            query=query.strip(),
        )

        prompt = (
            f"{self.SYSTEM_INSTRUCTION}\n\n"
            f"QUESTION: {query.strip()}\n\n"
            f"{context}\n"
            "Report:"
        )

        try:
            if on_token is not None:
                report = self.llm_client.generate(
                    prompt, on_token=on_token
                )
            else:
                report = self.llm_client.generate(prompt)

            if not isinstance(report, str) or not report.strip():
                raise ResearchSynthesisError(
                    "The LLM returned an empty research report."
                )

            report = self._remove_generated_sources_section(
                report.strip()
            )

            if on_stage is not None:
                on_stage("validate")

            validation = self.citation_validator.validate(
                report=report,
                source_count=len(usable_sources),
            )

            self.last_validation = validation

            validation_section = self._build_validation_section(
                validation
            )

            sources_section = self._build_sources_section(
                usable_sources, rejected
            )

            return (
                f"{report}\n\n"
                f"{validation_section}\n\n"
                f"{sources_section}"
            )

        except ResearchSynthesisError:
            raise

        except Exception as error:
            raise ResearchSynthesisError(
                f"Unable to generate the research report: {error}"
            ) from error