
from src.graph.workflow import run_research


if __name__ == "__main__":

    topic = "Applications of Artificial Intelligence in Healthcare"

    print("\nStarting Multi-Agent Research System...")
    print("=" * 60)

    result = run_research(
        topic="Applications of Artificial Intelligence in Healthcare",
        provider="ollama"
    )

    print("\nRESEARCH PLAN:")
    for task in result.get("research_plan", []):
        print("-", task)

    print("\nKEY INSIGHTS:")
    for insight in result.get("key_insights", []):
        print("-", insight)

    print("\nREVIEW STATUS:")
    print("Approved:", result.get("review_approved"))
    print("Revisions:", result.get("revision_count"))

    print("\nREVIEW FEEDBACK:")
    print(result.get("review_feedback", ""))

    print("\nFINAL RESEARCH REPORT:")
    print("=" * 60)
    print(result.get("final_report", "No report generated."))
