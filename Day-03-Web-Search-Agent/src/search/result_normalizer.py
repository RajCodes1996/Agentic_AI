
from dataclasses import dataclass
from math import isfinite
from urllib.parse import urlsplit

@dataclass(frozen=True)
class SearchResult:
    """
    Standardized representation of a web search result.
    """

    title: str
    url: str
    content: str
    score: float | None
    source: str

    def to_dict(self):
        """Convert the result into a dictionary."""

        return {
            "title": self.title,
            "url": self.url,
            "content": self.content,
            "score": self.score,
            "source": self.source,
        }

class SearchResultNormalizer:
    """
    Converts raw search-provider responses into
    standardized SearchResult objects.
    """

    @staticmethod
    def normalize(response: dict) -> list[SearchResult]:

        # Validate the main response
        if not isinstance(response, dict):
            raise ValueError(
                "Search response must be a dictionary."
            )

        raw_results = response.get("results", [])

        if not isinstance(raw_results, list):
            raise ValueError(
                "Search response results must be a list."
            )

        normalized_results = []

        for item in raw_results:

            # Skip malformed result entries
            if not isinstance(item, dict):
                continue

            title = item.get("title")
            url = item.get("url")
            content = item.get("content", "")

            # Validate title
            if not isinstance(title, str) or not title.strip():
                continue

            # Validate URL
            if not isinstance(url, str):
                continue

            url = url.strip()

            try:
                parsed_url = urlsplit(url)

                if (
                    parsed_url.scheme.lower() not in ("http", "https")
                    or not parsed_url.hostname
                ):
                    continue

                hostname = parsed_url.hostname.lower()

                # Remove www. for cleaner source names
                source = (
                    hostname[4:]
                    if hostname.startswith("www.")
                    else hostname
                )

            except ValueError:
                continue

            # Validate content
            if not isinstance(content, str):
                content = ""

            # Validate relevance score
            score = item.get("score")

            if (
                isinstance(score, (int, float))
                and not isinstance(score, bool)
                and isfinite(score)
            ):
                score = float(score)
            else:
                score = None

            result = SearchResult(
                title=title.strip(),
                url=url,
                content=content.strip(),
                score=score,
                source=source,
            )

            normalized_results.append(result)

        return normalized_results