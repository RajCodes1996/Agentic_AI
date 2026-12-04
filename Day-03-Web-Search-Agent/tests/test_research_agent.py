
import pytest

from src.pipeline.research_agent import (
    ResearchAgent,
    ResearchAgentError,
)
from src.synthesis.synthesizer import ResearchSynthesisError


class FakeSearchPipeline:

    def __init__(self, results=None):
        self.results = results or []
        self.received_query = None
        self.received_max_results = None

    def run(self, query, max_results):
        self.received_query = query
        self.received_max_results = max_results
        return self.results


class FakeSynthesizer:

    def __init__(self, report="Generated research report"):
        self.report = report
        self.last_validation = "validation-result"
        self.received_query = None
        self.received_results = None

    def synthesize(self, query, research_results):
        self.received_query = query
        self.received_results = research_results
        return self.report


def sample_results():
    return [
        {
            "title": "AI Research",
            "content": "Artificial intelligence research content.",
        }
    ]


def test_research_agent_generates_report():
    pipeline = FakeSearchPipeline(results=sample_results())
    synthesizer = FakeSynthesizer()

    agent = ResearchAgent(
        search_pipeline=pipeline,
        synthesizer=synthesizer,
    )

    result = agent.research("Artificial Intelligence")

    assert result.query == "Artificial Intelligence"
    assert result.report == "Generated research report"
    assert result.research_results == sample_results()


def test_research_agent_passes_query_to_search():
    pipeline = FakeSearchPipeline(results=sample_results())
    synthesizer = FakeSynthesizer()

    agent = ResearchAgent(pipeline, synthesizer)
    agent.research("Machine Learning", max_results=3)

    assert pipeline.received_query == "Machine Learning"
    assert pipeline.received_max_results == 3


def test_research_agent_passes_results_to_synthesizer():
    pipeline = FakeSearchPipeline(results=sample_results())
    synthesizer = FakeSynthesizer()

    agent = ResearchAgent(pipeline, synthesizer)
    agent.research("AI")

    assert synthesizer.received_query == "AI"
    assert synthesizer.received_results == sample_results()


def test_research_agent_returns_citation_validation():
    pipeline = FakeSearchPipeline(results=sample_results())
    synthesizer = FakeSynthesizer()

    agent = ResearchAgent(pipeline, synthesizer)
    result = agent.research("AI")

    assert result.citation_validation == "validation-result"


def test_research_agent_rejects_empty_query():
    agent = ResearchAgent(
        FakeSearchPipeline(results=sample_results()),
        FakeSynthesizer(),
    )

    with pytest.raises(ResearchAgentError):
        agent.research(" ")


@pytest.mark.parametrize("max_results", [0, 21, -1, True, "5"])
def test_research_agent_rejects_invalid_max_results(max_results):
    agent = ResearchAgent(
        FakeSearchPipeline(results=sample_results()),
        FakeSynthesizer(),
    )

    with pytest.raises(ResearchAgentError):
        agent.research("AI", max_results=max_results)


def test_research_agent_handles_no_search_results():
    agent = ResearchAgent(
        FakeSearchPipeline(results=[]),
        FakeSynthesizer(),
    )

    with pytest.raises(ResearchAgentError, match="No research results"):
        agent.research("AI")


def test_research_agent_handles_synthesis_failure():
    class FailingSynthesizer:

        last_validation = None

        def synthesize(self, query, research_results):
            raise ResearchSynthesisError("Synthesis failed")

    agent = ResearchAgent(
        FakeSearchPipeline(results=sample_results()),
        FailingSynthesizer(),
    )

    with pytest.raises(
        ResearchAgentError,
        match="Research report generation failed",
    ):
        agent.research("AI")
