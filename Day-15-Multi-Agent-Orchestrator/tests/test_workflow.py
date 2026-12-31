import pandas as pd

from src.graph.workflow import build_workflow


class FakeLLM:
    def __init__(self):
        self.review_count = 0

    def generate(self, prompt, system_prompt=None, **kwargs):
        if "Create a practical step-by-step plan" in prompt:
            return (
                '{"objective":"Analyze sales",'
                '"steps":["Analyze data","Create report"]}'
            )

        if "Create concise, specific business insights" in prompt:
            return (
                '{"key_findings":["Sales vary by product"],'
                '"recommendations":["Review product performance"]}'
            )

        if "Prepare a professional business analysis report" in prompt:
            return (
                "# Sales Analysis Report\n\n"
                "The dataset contains sales across products and regions."
            )

        if "Review this business analysis report" in prompt:
            self.review_count += 1

            return (
                '{"approved":true,'
                '"feedback":"Report approved",'
                '"suggestions":[]}'
            )

        raise ValueError("Unexpected LLM prompt")


def test_complete_workflow():
    llm = FakeLLM()
    workflow = build_workflow(llm)

    dataframe = pd.DataFrame({
        "Product": ["A", "B", "A", "C"],
        "Sales": [100, 200, 150, 300],
        "Region": ["North", "South", "North", "West"],
    })

    result = workflow.invoke({
        "goal": "Analyze sales performance and recommend improvements.",
        "dataframe": dataframe,
        "errors": [],
        "review_attempts": 0,
    })

    assert not result.get("errors"), result.get("errors")
    assert result["plan"]["objective"] == "Analyze sales"
    assert result["dataset_summary"]["rows"] == 4
    assert result["insights"]["key_findings"]
    assert "Sales Analysis Report" in result["report"]
    assert result["review_approved"] is True
    assert result["final_output"]
    assert llm.review_count == 1


def test_workflow_revises_rejected_report():
    class RevisionLLM(FakeLLM):
        def generate(self, prompt, system_prompt=None, **kwargs):
            if "Review this business analysis report" in prompt:
                self.review_count += 1

                if self.review_count == 1:
                    return (
                        '{"approved":false,'
                        '"feedback":"Add more detail",'
                        '"suggestions":["Expand findings"]}'
                    )

                return (
                    '{"approved":true,'
                    '"feedback":"Revision approved",'
                    '"suggestions":[]}'
                )

            return super().generate(
                prompt,
                system_prompt,
                **kwargs,
            )

    llm = RevisionLLM()
    workflow = build_workflow(llm)

    dataframe = pd.DataFrame({
        "Product": ["A", "B"],
        "Sales": [100, 200],
    })

    result = workflow.invoke({
        "goal": "Analyze product sales.",
        "dataframe": dataframe,
        "errors": [],
        "review_attempts": 0,
    })

    assert not result.get("errors"), result.get("errors")
    assert result["review_approved"] is True
    assert result["review_attempts"] == 2
    assert llm.review_count == 2
    assert "APPROVED" in result["final_output"]