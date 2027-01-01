import os
import time

from google import genai
from google.genai import types

from src.llm.base import BaseLLM

_TRANSIENT = ("503", "429", "unavailable", "overloaded", "resource_exhausted")


class GeminiProvider(BaseLLM):

    max_context_chars = 12000

    def __init__(
        self,
        model_name: str | None = None,
        api_key: str | None = None,
        client=None,
        max_retries: int = 3,
    ):

        self.model_name = (
            model_name
            or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        )
        self.max_retries = max_retries
        self.max_output_tokens = int(
            os.getenv("GEMINI_MAX_OUTPUT_TOKENS", "1500")
        )

        if client is not None:
            self.client = client
        else:
            resolved_api_key = api_key or os.getenv("GEMINI_API_KEY")

            if not resolved_api_key:
                raise ValueError(
                    "GEMINI_API_KEY is missing. Add it to your .env file."
                )

            self.client = genai.Client(api_key=resolved_api_key)

    def _call(self, prompt: str, system_instruction: str | None):
        """Call Gemini with thinking disabled (faster) and retry on
        temporary overload errors (503/429) with exponential backoff."""

        thinking = True
        attempt = 0

        while True:
            kwargs = {
                "max_output_tokens": self.max_output_tokens,
                "temperature": 0.2,
            }
            if system_instruction:
                kwargs["system_instruction"] = system_instruction
            if thinking:
                kwargs["thinking_config"] = types.ThinkingConfig(
                    thinking_budget=0
                )

            try:
                return self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(**kwargs),
                )
            except Exception as exc:
                message = str(exc).lower()

                # Model rejected the thinking setting: retry without it.
                if thinking and "thinking" in message:
                    thinking = False
                    continue

                if attempt < self.max_retries and any(
                    token in message for token in _TRANSIENT
                ):
                    time.sleep(2 ** attempt)
                    attempt += 1
                    continue

                raise

    def generate(
        self,
        prompt: str,
        system_instruction: str | None = None
    ) -> str:

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        system = (
            system_instruction.strip()
            if system_instruction and system_instruction.strip()
            else None
        )

        try:
            response = self._call(prompt.strip(), system)
            content = response.text

        except Exception as exc:
            raise RuntimeError(
                "Gemini generation failed. Check your API key, "
                "model availability, and network connection."
            ) from exc

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Gemini returned an empty response.")

        return content.strip()