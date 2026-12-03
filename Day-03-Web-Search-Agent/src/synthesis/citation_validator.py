
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class CitationValidationResult:
    """Stores the outcome of research citation validation."""

    report: str
    valid_source_numbers: tuple
    invalid_source_numbers: tuple
    malformed_citations: tuple

    @property
    def has_citations(self):
        return bool(
            self.valid_source_numbers
            or self.invalid_source_numbers
            or self.malformed_citations
        )

    @property
    def is_valid(self):
        return (
            self.has_citations
            and not self.invalid_source_numbers
            and not self.malformed_citations
        )

    @property
    def issues(self):
        problems = []

        if self.invalid_source_numbers:
            problems.append(
                f"References to unavailable sources: "
                f"{self.invalid_source_numbers}"
            )

        if self.malformed_citations:
            problems.append(
                f"Incorrect citation format: "
                f"{self.malformed_citations}"
            )

        if not self.has_citations:
            problems.append("No source citations were found.")

        return tuple(problems)


class CitationValidator:
    """
    Validates source references in an AI-generated research report.

    Required citation format: [Source 1], [Source 2], etc.
    """

    CITATION_PATTERN = re.compile(
        r"\[Source\s+(\d+)\]",
        re.IGNORECASE
    )

    NUMERIC_CITATION_PATTERN = re.compile(
        r"(?<!\w)\[(\d+)\](?!\w)"
    )

    @staticmethod
    def _unique_numbers(numbers):
        return tuple(dict.fromkeys(numbers))

    def validate(self, report: str, source_count: int):

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Research report cannot be empty.")

        if (
            isinstance(source_count, bool)
            or not isinstance(source_count, int)
            or source_count < 1
        ):
            raise ValueError(
                "source_count must be a positive integer."
            )

        valid_matches = self.CITATION_PATTERN.findall(report)

        valid_numbers = []
        invalid_numbers = []

        for match in valid_matches:

            source_number = int(match)

            if 1 <= source_number <= source_count:
                valid_numbers.append(source_number)
            else:
                invalid_numbers.append(source_number)

        malformed_matches = (
            self.NUMERIC_CITATION_PATTERN.findall(report)
        )

        return CitationValidationResult(
            report=report,
            valid_source_numbers=self._unique_numbers(
                valid_numbers
            ),
            invalid_source_numbers=self._unique_numbers(
                invalid_numbers
            ),
            malformed_citations=self._unique_numbers(
                int(number) for number in malformed_matches
            ),
        )
