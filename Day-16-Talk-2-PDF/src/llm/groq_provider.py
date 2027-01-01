import os

import requests

from src.llm.base import BaseLLM

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


class GroqProvider(BaseLLM):

    max_context_chars = 12000

    def __init__(self, model_name: str | None = None, api_key: str | None = None, session=None):
        self.model_name = model_name or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        self.api_key = api_key or os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")

        self.session = session or requests

    def generate(self, prompt: str, system_instruction: str | None = None) -> str:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        messages = []
        if system_instruction and system_instruction.strip():
            messages.append({"role": "system", "content": system_instruction.strip()})
        messages.append({"role": "user", "content": prompt.strip()})

        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": 0.2,
            "max_completion_tokens": int(os.getenv("GROQ_MAX_TOKENS", "1500")),
        }
        # gpt-oss models reason first: keep that short and out of the answer.
        if "gpt-oss" in self.model_name:
            payload["reasoning_effort"] = "low"
            payload["include_reasoning"] = False

        try:
            response = self.session.post(
                GROQ_URL,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
                timeout=60,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
        except Exception as exc:
            raise RuntimeError(
                f"Groq generation failed ({exc}). Check your API key, "
                "model name and rate limits."
            ) from exc

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Groq returned an empty response.")

        return content.strip()
