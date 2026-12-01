
from types import SimpleNamespace

from src.pipeline.search_pipeline import SearchPipeline
from src.extraction.webpage_extractor import WebpageExtractionError


class FakeSearchClient:
    def search(self, query, max_results=None):
        return {
            "results": [
                {
                    "title": "AI Research",
                    "url": "https://example.com/article#section1",
                    "content": "Original search snippet.",
                    "score": 0.9,
                },
                {
                    "title": "AI Research Duplicate",
                    "url": "https://example.com/article#section2",
                    "content": "Duplicate snippet.",
                    "score": 0.8,
                },
                {
                    "title": "Machine Learning",
                    "url": "https://example.org/ml",
                    "content": "ML search snippet.",
                    "score": 0.7,
                },
            ]
        }


class FakeExtractor:
    def extract(self, url):
        if "example.org" in url:
            raise WebpageExtractionError("Website unavailable.")

        return SimpleNamespace(
            title="Extracted AI Article",
            url=url,
            text="Full extracted article content.",
            status_code=200,
        )


def test_pipeline_enriches_search_results():
    pipeline = SearchPipeline(
        search_client=FakeSearchClient(),
        extractor=FakeExtractor(),
    )

    results = pipeline.run("Artificial Intelligence")

    assert len(results) == 2

    assert results[0].title == "Extracted AI Article"
    assert results[0].content == "Full extracted article content."
    assert results[0].extraction_status == "success"


def test_pipeline_removes_duplicate_urls():
    pipeline = SearchPipeline(
        search_client=FakeSearchClient(),
        extractor=FakeExtractor(),
    )

    results = pipeline.run("Artificial Intelligence")

    urls = [result.url.split("#")[0] for result in results]

    assert len(urls) == len(set(urls))


def test_pipeline_preserves_snippet_on_extraction_failure():
    pipeline = SearchPipeline(
        search_client=FakeSearchClient(),
        extractor=FakeExtractor(),
    )

    results = pipeline.run("Artificial Intelligence")

    failed_result = next(
        result for result in results
        if result.extraction_status == "failed"
    )

    assert failed_result.content == "ML search snippet."
    assert failed_result.extraction_error == "Website unavailable."


def test_pipeline_returns_empty_list_for_no_results():
    class EmptySearchClient:
        def search(self, query, max_results=None):
            return {"results": []}

    pipeline = SearchPipeline(
        search_client=EmptySearchClient(),
        extractor=FakeExtractor(),
    )

    results = pipeline.run("Unknown topic")

    assert results == []


def test_pipeline_passes_query_to_search_client():
    class TrackingSearchClient:
        def __init__(self):
            self.received_query = None

        def search(self, query, max_results=None):
            self.received_query = query
            return {"results": []}

    client = TrackingSearchClient()

    pipeline = SearchPipeline(
        search_client=client,
        extractor=FakeExtractor(),
    )

    pipeline.run("Deep Learning")

    assert client.received_query == "Deep Learning"