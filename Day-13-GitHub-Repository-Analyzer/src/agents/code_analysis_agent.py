
from src.llm.llm_client import LLMClient


class CodeAnalysisAgent:

    MAX_FILES = 5
    MAX_CHARACTERS = 12000

    SYSTEM_PROMPT = """
You are an experienced software engineer and code reviewer.

Analyze the supplied source code accurately.

Your analysis should explain:
1. The purpose of the code.
2. Its main functionality.
3. Important classes, functions, and responsibilities.
4. Potential code-quality concerns.
5. Practical improvement suggestions.

Only make observations supported by the supplied code.
Do not invent functionality or claim that code was executed.
If the available code is insufficient, clearly state the limitation.
"""

    def __init__(self, llm_client=None):
        self.llm_client = llm_client or LLMClient()

    def analyze(self, file_contents):

        if not isinstance(file_contents, dict):
            raise ValueError(
                "File contents must be a dictionary."
            )

        if not file_contents:
            raise ValueError(
                "No source files were provided for analysis."
            )

        selected_files = []
        total_characters = 0

        for file_path, content in file_contents.items():

            if not isinstance(file_path, str):
                continue

            if not isinstance(content, str):
                continue

            if not content.strip():
                continue

            remaining = (
                self.MAX_CHARACTERS - total_characters
            )

            if remaining <= 0:
                break

            if len(selected_files) >= self.MAX_FILES:
                break

            limited_content = content[:remaining]

            selected_files.append({
                "path": file_path,
                "content": limited_content
            })

            total_characters += len(limited_content)

        if not selected_files:
            raise ValueError(
                "No valid source code was provided for analysis."
            )

        code_context = []

        for file in selected_files:
            code_context.append(
                f"FILE: {file['path']}\n"
                f"```text\n{file['content']}\n```"
            )

        prompt = (
            "Analyze the following repository source files.\n\n"
            + "\n\n".join(code_context)
            + "\n\nProvide a structured technical analysis."
        )

        analysis = self.llm_client.generate(
            prompt=prompt,
            system_prompt=self.SYSTEM_PROMPT,
            max_tokens=700,
            temperature=0.2
        )

        return {
            "analysis": analysis,
            "files_analyzed": [
                file["path"] for file in selected_files
            ],
            "total_files_analyzed": len(selected_files),
            "characters_analyzed": total_characters
        }