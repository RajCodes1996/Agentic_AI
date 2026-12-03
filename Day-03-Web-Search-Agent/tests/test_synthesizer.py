from types import SimpleNamespace

import pytest

from src.synthesis.synthesizer import (
    ResearchSynthesisError,
    ResearchSynthesizer,
)


class FakeLLMClient:
    def __init__(self, response="Generated research report"):
        self.response = response
        self.received_prompt = None

    def generate(self, prompt):
        self.received_prompt = prompt
        return self.response


def create_research_result(
    content="Artificial Intelligence is advancing rapidly.",
):
    return SimpleNamespace(
        title="AI Research",
        url="https://example.com/ai",
        source="example.com",
        score=0.9,
        content=content,
        extraction_status="success",
    )


def test_synthesizer_generates_report():
    fake_llm = FakeLLMClient()
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    report = synthesizer.synthesize(
        "Explain AI developments",
        [create_research_result()],
    )

    assert "Generated research report" in report
    assert "## Citation Validation" in report
    assert "## Sources" in report


def test_synthesizer_generates_sources_programmatically():
    fake_llm = FakeLLMClient(
        response="AI is advancing rapidly [Source 1]."
    )
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    report = synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert "[Source 1] [AI Research](https://example.com/ai)" in report


def test_synthesizer_removes_llm_generated_sources():
    fake_llm = FakeLLMClient(
        response=(
            "AI is advancing [Source 1].\n\n"
            "## Sources\n"
            "- Fake source [Source 99]"
        )
    )
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    report = synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert "Fake source" not in report
    assert "https://example.com/ai" in report


def test_synthesizer_detects_invalid_citations():
    fake_llm = FakeLLMClient(
        response="AI is advancing rapidly [Source 4]."
    )
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    report = synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert not synthesizer.last_validation.is_valid
    assert "unavailable sources" in report


def test_synthesizer_detects_missing_citations():
    fake_llm = FakeLLMClient(
        response="Artificial Intelligence is advancing rapidly."
    )
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    report = synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert not synthesizer.last_validation.has_citations
    assert "No source citations were found" in report


def test_synthesizer_accepts_valid_citations():
    fake_llm = FakeLLMClient(
        response="AI is advancing rapidly [Source 1]."
    )
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert synthesizer.last_validation.is_valid


def test_synthesizer_includes_research_question():
    fake_llm = FakeLLMClient()
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    synthesizer.synthesize(
        "Explain machine learning",
        [create_research_result()],
    )

    assert "Explain machine learning" in fake_llm.received_prompt


def test_synthesizer_includes_source_context():
    fake_llm = FakeLLMClient()
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert "Artificial Intelligence is advancing rapidly." in (
        fake_llm.received_prompt
    )


def test_synthesizer_includes_citation_instructions():
    fake_llm = FakeLLMClient()
    synthesizer = ResearchSynthesizer(llm_client=fake_llm)

    synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert "[Source 1]" in fake_llm.received_prompt


def test_synthesizer_rejects_empty_query():
    synthesizer = ResearchSynthesizer(llm_client=FakeLLMClient())

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize(
            "   ",
            [create_research_result()],
        )


def test_synthesizer_rejects_empty_results():
    synthesizer = ResearchSynthesizer(llm_client=FakeLLMClient())

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize("Explain AI", [])


def test_synthesizer_rejects_invalid_results():
    synthesizer = ResearchSynthesizer(llm_client=FakeLLMClient())

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize("Explain AI", "invalid")


def test_synthesizer_handles_llm_failure():
    class FailingLLMClient:
        def generate(self, prompt):
            raise RuntimeError("LLM unavailable")

    synthesizer = ResearchSynthesizer(llm_client=FailingLLMClient())

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize(
            "Explain AI",
            [create_research_result()],
        )


def test_synthesizer_rejects_empty_llm_response():
    synthesizer = ResearchSynthesizer(
        llm_client=FakeLLMClient(response="   ")
    )

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize(
            "Explain AI",
            [create_research_result()],
        )