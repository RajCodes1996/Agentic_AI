
from src.graph.workflow import build_workflow
from src.llm.llm_client import LLMClient

class OrchestrationService:
    """Service layer for running the multi-agent workflow."""

    def __init__(self, llm=None):
        self.llm = llm or LLMClient()
        if llm is None:
            self.llm.warmup()
        self.workflow = build_workflow(self.llm)

    def run(self, goal, dataframe, on_token=None):
        """Execute the workflow against an uploaded DataFrame."""

        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("Please provide a business objective.")

        if dataframe is None:
            raise ValueError("Please upload a CSV dataset.")

        if dataframe.empty:
            raise ValueError("The uploaded dataset is empty.")

        initial_state = {
            "goal": goal.strip(),
            "dataframe": dataframe,
            "errors": [],
            "review_attempts": 0,
            "on_token": on_token,
        }

        result = self.workflow.invoke(initial_state)

        if result.get("errors"):
            raise RuntimeError(
                "Workflow encountered an error: "
                + "; ".join(result["errors"])
            )

        if not result.get("final_output"):
            raise RuntimeError(
                "Workflow finished without producing a final report."
            )

        return result