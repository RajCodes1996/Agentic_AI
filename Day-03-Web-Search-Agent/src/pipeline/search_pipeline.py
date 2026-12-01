
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

from src.search.tavily_client import WebSearchClient
from src.search.result_normalizer import SearchResultNormalizer
from src.extraction.webpage_extractor import (
    WebpageExtractor,
    WebpageExtractionError,
)
from src.extraction.url_validator import UnsafeURLError


@dataclass(frozen=True)
class ResearchResult:
    """A search result enriched with extracted webpage content."""

    title: str
    url: str
    source: str
    score: float | None
    content: str
    extraction_status: str
    extraction_error: str | None = None


class SearchPipeline:
    """Coordinates search, normalization and webpage extraction."""

    def __init__(self, search_client=None, extractor=None):
        self.search_client = search_client or WebSearchClient()
        self.extractor = extractor or WebpageExtractor()
        self.normalizer = SearchResultNormalizer()

    @staticmethod
    def _canonical_url(url: str) -> str:
        """Remove fragments and normalize URL host/path for deduplication."""

        parsed = urlsplit(url)

        return urlunsplit((
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path.rstrip("/") or "/",
            parsed.query,
            "",
        ))

    def run(self, query: str, max_results: int = None) -> list[ResearchResult]:
        """Search the web and enrich results with extracted content."""

        raw_response = self.search_client.search(
            query=query,
            max_results=max_results,
        )

        search_results = self.normalizer.normalize(raw_response)

        research_results = []
        seen_urls = set()

        for result in search_results:
            canonical_url = self._canonical_url(result.url)

            # Avoid processing duplicate search results.
            if canonical_url in seen_urls:
                continue

            seen_urls.add(canonical_url)

            try:
                page = self.extractor.extract(result.url)

                research_results.append(
                    ResearchResult(
                        title=page.title or result.title,
                        url=page.url,
                        source=result.source,
                        score=result.score,
                        content=page.text,
                        extraction_status="success",
                    )
                )

            except (WebpageExtractionError, UnsafeURLError) as error:
                # Preserve the search snippet if webpage extraction fails.
                research_results.append(
                    ResearchResult(
                        title=result.title,
                        url=result.url,
                        source=result.source,
                        score=result.score,
                        content=result.content,
                        extraction_status="failed",
                        extraction_error=str(error),
                    )
                )

        return research_results
