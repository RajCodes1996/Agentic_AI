
class EvaluatorAgent:
    """Evaluates workflow execution and generates a performance report."""

    def evaluate(self, execution_result):
        if not isinstance(execution_result, dict):
            raise ValueError("Execution result must be a dictionary.")

        results = execution_result.get("results")

        if not isinstance(results, list):
            raise ValueError("Execution results must be a list.")

        if not results:
            raise ValueError("Cannot evaluate an empty execution.")

        total_tasks = len(results)

        successful_tasks = sum(
            1 for task in results
            if isinstance(task, dict) and task.get("success") is True
        )

        failed_tasks = total_tasks - successful_tasks

        success_rate = round(
            (successful_tasks / total_tasks) * 100,
            2,
        )

        failed_details = [
            {
                "task_id": task.get("task_id"),
                "description": task.get("description"),
                "error": task.get("error"),
            }
            for task in results
            if isinstance(task, dict) and task.get("success") is not True
        ]

        if failed_tasks == 0:
            status = "completed"
            feedback = "All workflow tasks completed successfully."

        elif successful_tasks > 0:
            status = "partially_completed"
            feedback = (
                f"{successful_tasks} of {total_tasks} tasks succeeded. "
                "Review the failed tasks before considering the workflow complete."
            )

        else:
            status = "failed"
            feedback = "All workflow tasks failed. Review the errors and retry."

        return {
            "goal": execution_result.get("goal", ""),
            "status": status,
            "total_tasks": total_tasks,
            "successful_tasks": successful_tasks,
            "failed_tasks": failed_tasks,
            "success_rate": success_rate,
            "failed_details": failed_details,
            "feedback": feedback,
        }