
from types import SimpleNamespace

import pytest

from src.synthesis.context_builder import ResearchContextBuilder


def create_result(
    title="AI Research",
    url="https://example.com/ai",
    source="example.com",
    content="Artificial Intelligence is evolving.",
    status="success",
):
    return SimpleNamespace(
        title=title,
        url=url,
        source=source,
        content=content,
        extraction_status=status,
    )


def test_build_formats_research_source():
    results = [create_result()]

    context = ResearchContextBuilder.build(results)

    assert "RESEARCH SOURCE 1" in context
    assert "AI Research" in context
    assert "https://example.com/ai" in context
    assert "Artificial Intelligence is evolving." in context


def test_build_numbers_multiple_sources():
    results = [
        create_result(title="Source One"),
        create_result(title="Source Two"),
    ]

    context = ResearchContextBuilder.build(results)

    assert "RESEARCH SOURCE 1" in context
    assert "RESEARCH SOURCE 2" in context


def test_build_handles_empty_list():
    context = ResearchContextBuilder.build([])

    assert context == "No research sources are available."


def test_build_rejects_invalid_input():
    with pytest.raises(TypeError):
        ResearchContextBuilder.build("invalid input")


def test_build_skips_empty_content():
    results = [
        create_result(content=""),
        create_result(content="Useful research content."),
    ]

    context = ResearchContextBuilder.build(results)

    assert "RESEARCH SOURCE 1" in context
    assert "Useful research content." in context
    assert "AI Research" in context


def test_build_limits_individual_source_content():
    long_content = "A" * 10000
    results = [create_result(content=long_content)]

    context = ResearchContextBuilder.build(results)

    assert len("A" * 6000) <= len(context)
    assert "A" * 6001 not in context


def test_build_limits_total_context():
    results = [
        create_result(
            title=f"Source {index}",
            content="X" * 6000,
        )
        for index in range(10)
    ]

    context = ResearchContextBuilder.build(results)

    assert len(context) <= ResearchContextBuilder.MAX_TOTAL_CHARS + 200


def test_build_preserves_failed_extraction_snippet():
    results = [
        create_result(
            content="Original Tavily search snippet.",
            status="failed",
        )
    ]

    context = ResearchContextBuilder.build(results)

    assert "Extraction Status: failed" in context
    assert "Original Tavily search snippet." in context


def test_build_marks_external_content_as_untrusted():
    context = ResearchContextBuilder.build([create_result()])

    assert "untrusted source material" in context
