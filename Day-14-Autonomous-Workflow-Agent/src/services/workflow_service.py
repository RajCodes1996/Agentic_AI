
from src.agents.planner_agent import PlannerAgent
from src.agents.executor_agent import ExecutorAgent
from src.agents.evaluator_agent import EvaluatorAgent


class WorkflowService:
    """Coordinates planning, execution, and evaluation."""

    def __init__(
        self,
        planner,
        executor,
        evaluator=None,
    ):
        self.planner = planner
        self.executor = executor
        self.evaluator = evaluator or EvaluatorAgent()

    def run(self, goal):
        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("Goal cannot be empty.")

        plan = self.planner.create_plan(goal)

        execution_result = self.executor.execute_plan(plan)

        evaluation_result = self.evaluator.evaluate(
            execution_result
        )

        return {
            "plan": plan.model_dump(),
            "execution": execution_result,
            "evaluation": evaluation_result,
        }