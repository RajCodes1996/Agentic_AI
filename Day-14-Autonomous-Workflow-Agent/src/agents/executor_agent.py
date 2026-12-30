class ExecutorAgent:
    """Executes planned workflow tasks using registered tools."""

    def __init__(self, tool_registry, max_retries=1):
        if not isinstance(max_retries, int) or max_retries < 0:
            raise ValueError("max_retries cannot be negative.")

        self.tool_registry = tool_registry
        self.max_retries = max_retries

    def execute_plan(self, plan):
        """Execute workflow tasks sequentially."""

        results = []

        for task in plan.tasks:
            task_result = self._execute_task(task)
            results.append(task_result)

        successful = sum(
            1 for result in results if result["success"]
        )

        return {
            "goal": plan.goal,
            "total_tasks": len(results),
            "successful_tasks": successful,
            "failed_tasks": len(results) - successful,
            "success": successful == len(results),
            "results": results,
        }

    def _execute_task(self, task):
        attempts = 0
        last_error = None

        while attempts <= self.max_retries:
            attempts += 1

            try:
                output = self.tool_registry.execute(
                    task.tool_name,
                    task.input_data,
                )

                return {
                    "task_id": task.task_id,
                    "description": task.description,
                    "tool_name": task.tool_name,
                    "success": True,
                    "attempts": attempts,
                    "output": output,
                    "error": None,
                }

            except Exception as exc:
                last_error = str(exc)

        return {
            "task_id": task.task_id,
            "description": task.description,
            "tool_name": task.tool_name,
            "success": False,
            "attempts": attempts,
            "output": None,
            "error": last_error,
        }