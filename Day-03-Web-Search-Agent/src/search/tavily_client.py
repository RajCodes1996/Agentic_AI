from tavily import TavilyClient

from config.settings import settings

from src.search.exceptions import (
    InvalidSearchQueryError,
    SearchProviderError,
)


class WebSearchClient:

    def __init__(self):

        if settings.TAVILY_API_KEY:
            self.client = TavilyClient(
                api_key=settings.TAVILY_API_KEY
            )
        else:
            # Tavily supports limited keyless search
            self.client = TavilyClient()

    def search(self, query: str, max_results: int = None):

        # Validate query
        if not isinstance(query, str):
            raise InvalidSearchQueryError(
                "Search query must be a string."
            )

        query = query.strip()

        if not query:
            raise InvalidSearchQueryError(
                "Search query cannot be empty."
            )

        if len(query) > 400:
            raise InvalidSearchQueryError(
                "Search query cannot exceed 400 characters."
            )

        # Validate result count
        if max_results is None:
            max_results = settings.MAX_SEARCH_RESULTS

        if (
            isinstance(max_results, bool)
            or not isinstance(max_results, int)
            or not 1 <= max_results <= 20
        ):
            raise InvalidSearchQueryError(
                "max_results must be an integer between 1 and 20."
            )

        # Execute search
        try:

            response = self.client.search(
                query=query,
                search_depth="basic",
                topic="general",
                max_results=max_results,
                include_answer=False,
                include_raw_content=False,
                timeout=settings.REQUEST_TIMEOUT,
            )

            return response

        except Exception as error:

            raise SearchProviderError(
                "Unable to retrieve search results. "
                "Please check your connection and search provider."
            ) from error