from src.agents.writer_agent import WriterAgent

writer = WriterAgent(provider="groq")

report = writer.write(
    topic="Applications of Artificial Intelligence in Healthcare",
    research_findings=[
        """
        AI uses machine learning and deep learning to analyze
        healthcare data, support diagnosis, monitor patients,
        and assist medical research.
        """,
        """
        Major challenges include data privacy, algorithmic bias,
        clinical validation, and integration into hospital workflows.
        """
    ],
    analysis=(
        "AI can improve healthcare efficiency, but reliable "
        "clinical adoption requires validation, transparency, "
        "and responsible data governance."
    ),
    key_insights=[
        "Clinical validation is essential.",
        "Healthcare data privacy must be protected.",
        "Bias and interoperability remain major challenges."
    ]
)

print("\nWRITER OUTPUT")
print("=" * 60)
print(report)

print("\nREPORT LENGTH:", len(report.split()), "words")