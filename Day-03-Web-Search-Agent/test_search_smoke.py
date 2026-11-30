
from src.search.tavily_client import WebSearchClient
from src.search.result_normalizer import SearchResultNormalizer

from src.search.exceptions import (
    InvalidSearchQueryError,
    SearchProviderError,
)

def main():

    search_client = WebSearchClient()
    normalizer = SearchResultNormalizer()

    query = "Latest developments in Artificial Intelligence"

    print("\nStarting web search...\n")

    try:

        # Step 1: Retrieve raw Tavily response
        response = search_client.search(
            query=query,
            max_results=5
        )

        # Step 2: Normalize the response
        results = normalizer.normalize(response)

        # Step 3: Display standardized results
        print(f"Query: {query}")
        print(f"Results Found: {len(results)}")

        for index, result in enumerate(results, start=1):

            print(f"\nResult {index}")
            print("Title:", result.title)
            print("URL:", result.url)
            print("Source:", result.source)
            print("Score:", result.score)
            print("Content:", result.content[:200])

    except (InvalidSearchQueryError, SearchProviderError) as error:

        print("Search failed:", error)

if __name__ == "__main__":
    main()