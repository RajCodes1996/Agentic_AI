from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

from src.search.tavily_client import WebSearchClient
from src.search.result_normalizer import SearchResultNormalizer
from src.extraction.webpage_extractor import (
    WebpageExtractor,
    WebpageExtractionError,
)
from src.extraction.url_validator import UnsafeURLError
from src.synthesis.source_filter import SourceQualityFilter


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

    MAX_WORKERS = 4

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

    @staticmethod
    def _fallback(result, status, error):
        """Keep the search snippet when the page itself is unusable."""

        return ResearchResult(
            title=result.title,
            url=result.url,
            source=result.source,
            score=result.score,
            content=result.content,
            extraction_status=status,
            extraction_error=str(error),
        )

    def _process(self, result) -> ResearchResult:
        """Extract one page. Never raises, so one bad page can't stop the run."""

        try:
            page = self.extractor.extract(result.url)

        except (WebpageExtractionError, UnsafeURLError) as error:
            return self._fallback(result, "failed", error)

        except Exception as error:
            return self._fallback(result, "failed", error)

        # "Successful" extraction can still be a block or placeholder page.
        reason = SourceQualityFilter.reason_rejected(page.title, page.text)

        if reason:
            return self._fallback(result, "fallback_snippet", reason)

        return ResearchResult(
            title=page.title or result.title,
            url=page.url,
            source=result.source,
            score=result.score,
            content=page.text,
            extraction_status="success",
        )

    def run(self, query: str, max_results: int = None) -> list[ResearchResult]:
        """Search the web and enrich results with extracted content."""

        raw_response = self.search_client.search(
            query=query,
            max_results=max_results,
        )

        search_results = self.normalizer.normalize(raw_response)

        unique_results = []
        seen_urls = set()

        for result in search_results:
            canonical_url = self._canonical_url(result.url)

            # Avoid processing duplicate search results.
            if canonical_url in seen_urls:
                continue

            seen_urls.add(canonical_url)
            unique_results.append(result)

        if not unique_results:
            return []

        # Pages are fetched in parallel; map() preserves result order.
        workers = min(self.MAX_WORKERS, len(unique_results))

        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(self._process, unique_results))