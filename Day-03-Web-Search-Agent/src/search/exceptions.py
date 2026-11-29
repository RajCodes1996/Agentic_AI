class WebSearchError(Exception):
    """Base exception for web search failures."""


class InvalidSearchQueryError(WebSearchError):
    """Raised when a search query is invalid."""


class SearchProviderError(WebSearchError):
    """Raised when the search provider fails."""