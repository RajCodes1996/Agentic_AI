
from src.pipeline.search_pipeline import SearchPipeline
from src.synthesis.synthesizer import (
    ResearchSynthesizer,
    ResearchSynthesisError,
)
from src.synthesis.llm_client import LLMProviderError
from src.search.exceptions import (
    InvalidSearchQueryError,
    SearchProviderError,
)


def main():

    query = "Latest developments in Artificial Intelligence"

    print("\n" + "=" * 70)
    print("          AI RESEARCH AGENT - LIVE END-TO-END TEST")
    print("=" * 70)

    try:

        # STEP 1: Search the web and extract webpage content
        print("\n[1/3] Searching the web and extracting content...")

        pipeline = SearchPipeline()

        results = pipeline.run(
            query=query,
            max_results=3
        )

        print(f"Search results retrieved: {len(results)}")

        if not results:
            print("No search results found. Stopping.")
            return

        # STEP 2: Display source information
        print("\n[2/3] Preparing research sources...")

        for index, result in enumerate(results, start=1):

            print(f"\nSource {index}: {result.title}")
            print("URL:", result.url)
            print("Extraction:", result.extraction_status)

        usable_results = [
            result for result in results
            if isinstance(result.content, str)
            and result.content.strip()
        ]

        if not usable_results:
            print("\nNo usable source content available.")
            return

        # STEP 3: Generate research report using Ollama
        print("\n[3/3] Generating research report with Ollama...")

        synthesizer = ResearchSynthesizer()

        report = synthesizer.synthesize(
            query=query,
            research_results=usable_results
        )

        print("\n" + "=" * 70)
        print("                 FINAL RESEARCH REPORT")
        print("=" * 70)

        print(report)

        print("\n" + "=" * 70)
        print("             LIVE END-TO-END TEST COMPLETED")
        print("=" * 70)

    except (
        InvalidSearchQueryError,
        SearchProviderError,
        ResearchSynthesisError,
        LLMProviderError,
    ) as error:

        print("\nAGENT EXECUTION FAILED:")
        print(error)


if __name__ == "__main__":
    main()
