
from types import SimpleNamespace

import pytest

from src.synthesis.synthesizer import (
    ResearchSynthesizer,
    ResearchSynthesisError,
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

    synthesizer = ResearchSynthesizer(
        llm_client=fake_llm
    )

    report = synthesizer.synthesize(
        "Explain AI developments",
        [create_research_result()],
    )

    assert report == "Generated research report"


def test_synthesizer_includes_research_question():

    fake_llm = FakeLLMClient()

    synthesizer = ResearchSynthesizer(
        llm_client=fake_llm
    )

    synthesizer.synthesize(
        "Explain machine learning",
        [create_research_result()],
    )

    assert "Explain machine learning" in fake_llm.received_prompt


def test_synthesizer_includes_source_context():

    fake_llm = FakeLLMClient()

    synthesizer = ResearchSynthesizer(
        llm_client=fake_llm
    )

    synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert "Artificial Intelligence is advancing rapidly." in (
        fake_llm.received_prompt
    )


def test_synthesizer_includes_citation_instructions():

    fake_llm = FakeLLMClient()

    synthesizer = ResearchSynthesizer(
        llm_client=fake_llm
    )

    synthesizer.synthesize(
        "Explain AI",
        [create_research_result()],
    )

    assert "[Source 1]" in fake_llm.received_prompt


def test_synthesizer_rejects_empty_query():

    synthesizer = ResearchSynthesizer(
        llm_client=FakeLLMClient()
    )

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize(
            "   ",
            [create_research_result()],
        )


def test_synthesizer_rejects_empty_results():

    synthesizer = ResearchSynthesizer(
        llm_client=FakeLLMClient()
    )

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize("Explain AI", [])


def test_synthesizer_rejects_invalid_results():

    synthesizer = ResearchSynthesizer(
        llm_client=FakeLLMClient()
    )

    with pytest.raises(ResearchSynthesisError):
        synthesizer.synthesize("Explain AI", "invalid")


def test_synthesizer_handles_llm_failure():

    class FailingLLMClient:

        def generate(self, prompt):
            raise RuntimeError("LLM unavailable")

    synthesizer = ResearchSynthesizer(
        llm_client=FailingLLMClient()
    )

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