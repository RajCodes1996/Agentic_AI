
from src.pipeline.search_pipeline import SearchPipeline
from src.search.exceptions import (
    InvalidSearchQueryError,
    SearchProviderError,
)
from src.extraction.webpage_extractor import WebpageExtractionError
from src.extraction.url_validator import UnsafeURLError


def main():

    pipeline = SearchPipeline()

    query = "Latest developments in Artificial Intelligence"

    print("\nStarting Web Search + Extraction Pipeline...\n")

    try:

        # Step 1: Search the web and extract webpage content
        results = pipeline.run(
            query=query,
            max_results=5
        )

        # Step 2: Display pipeline results
        print(f"Query: {query}")
        print(f"Results Found: {len(results)}")

        for index, result in enumerate(results, start=1):

            print(f"\n{'=' * 60}")
            print(f"RESULT {index}")
            print(f"{'=' * 60}")

            print("Title:", result.title)
            print("URL:", result.url)
            print("Source:", result.source)
            print("Search Score:", result.score)
            print("Extraction Status:", result.extraction_status)

            if result.extraction_status == "success":

                print("\nExtracted Webpage Content:")
                print(result.content[:700])

            else:

                print("\nExtraction Error:", result.extraction_error)
                print("Fallback Search Snippet:")
                print(result.content[:300])

    except (InvalidSearchQueryError, SearchProviderError) as error:

        print("\nSearch failed:", error)


if __name__ == "__main__":
    main()
