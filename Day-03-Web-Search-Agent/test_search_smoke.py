from src.search.tavily_client import WebSearchClient
from src.search.exceptions import (
    InvalidSearchQueryError,
    SearchProviderError,
)


def main():

    search_client = WebSearchClient()

    query = "Latest developments in Artificial Intelligence"

    print("\nStarting web search...\n")

    try:

        response = search_client.search(
            query=query,
            max_results=5
        )

        results = response.get("results", [])

        print(f"Query: {query}")
        print(f"Results Found: {len(results)}")

        for index, result in enumerate(results, start=1):

            print(f"\nResult {index}")
            print("Title:", result.get("title"))
            print("URL:", result.get("url"))
            print("Score:", result.get("score"))

    except (InvalidSearchQueryError, SearchProviderError) as error:

        print("Search failed:", error)


if __name__ == "__main__":
    main()