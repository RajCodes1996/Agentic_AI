
import pytest

from src.synthesis.citation_validator import CitationValidator


@pytest.fixture
def validator():
    return CitationValidator()


def test_accepts_valid_citations(validator):

    report = "AI is advancing rapidly [Source 1]."

    result = validator.validate(report, 3)

    assert result.is_valid
    assert result.valid_source_numbers == (1,)
    assert result.issues == ()


def test_accepts_multiple_valid_citations(validator):

    report = (
        "AI is developing rapidly [Source 1]. "
        "Machine learning is evolving [Source 2]."
    )

    result = validator.validate(report, 3)

    assert result.is_valid
    assert result.valid_source_numbers == (1, 2)


def test_detects_nonexistent_source(validator):

    report = "AI is advancing rapidly [Source 4]."

    result = validator.validate(report, 3)

    assert not result.is_valid
    assert result.invalid_source_numbers == (4,)


def test_detects_multiple_invalid_sources(validator):

    report = "AI research [Source 4] and [Source 5]."

    result = validator.validate(report, 3)

    assert not result.is_valid
    assert result.invalid_source_numbers == (4, 5)


def test_detects_incorrect_numeric_citation_format(validator):

    report = "AI is advancing rapidly [1]."

    result = validator.validate(report, 3)

    assert not result.is_valid
    assert result.malformed_citations == (1,)


def test_detects_missing_citations(validator):

    report = "Artificial Intelligence is advancing rapidly."

    result = validator.validate(report, 3)

    assert not result.is_valid
    assert not result.has_citations


def test_accepts_valid_and_flags_invalid_together(validator):

    report = (
        "AI is advancing [Source 1]. "
        "Robotics is evolving [Source 4]."
    )

    result = validator.validate(report, 3)

    assert not result.is_valid
    assert result.valid_source_numbers == (1,)
    assert result.invalid_source_numbers == (4,)


def test_rejects_empty_report(validator):

    with pytest.raises(ValueError):
        validator.validate("", 3)


def test_rejects_invalid_source_count(validator):

    with pytest.raises(ValueError):
        validator.validate("AI [Source 1]", 0)


def test_rejects_boolean_source_count(validator):

    with pytest.raises(ValueError):
        validator.validate("AI [Source 1]", True)