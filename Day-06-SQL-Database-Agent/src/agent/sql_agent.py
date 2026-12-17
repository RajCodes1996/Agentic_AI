
from src.sql.sql_generator import SQLGenerator
from src.sql.query_executor import QueryExecutor
from src.utils.result_formatter import ResultFormatter


class SQLAgent:
    """Orchestrates the natural-language-to-SQL workflow."""

    def __init__(self, db, llm_client=None, max_rows=500):
        self.generator = SQLGenerator(db, llm_client)
        self.executor = QueryExecutor(db, max_rows=max_rows)
        self.formatter = ResultFormatter()

    def run(self, question: str) -> dict:
        if not question or not question.strip():
            return {
                "success": False,
                "question": question,
                "sql": None,
                "dataframe": None,
                "summary": "Please enter a question.",
                "error": "Question cannot be empty."
            }

        try:
            sql = self.generator.generate(question)

            if not sql or sql.strip() == "INVALID_QUERY":
                return {
                    "success": False,
                    "question": question,
                    "sql": None,
                    "dataframe": None,
                    "summary": "Unable to generate a valid SQL query.",
                    "error": "SQL generation failed."
                }

            result = self.executor.execute(sql)
            formatted = self.formatter.format_result(result)

            return {
                "success": result["success"],
                "question": question,
                "sql": sql,
                "dataframe": formatted["dataframe"],
                "summary": formatted["summary"],
                "error": result.get("error")
            }

        except Exception:
            return {
                "success": False,
                "question": question,
                "sql": None,
                "dataframe": None,
                "summary": "An error occurred while processing your question.",
                "error": "Agent execution failed."
            }

    def dispose(self):
        self.executor.dispose()
