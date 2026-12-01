import os

import ollama

from src.llm.base import BaseLLM


class OllamaProvider(BaseLLM):

    # Local CPU inference is slow: keep prompts small.
    max_context_chars = int(os.getenv("OLLAMA_CONTEXT_CHARS", "4000"))

    def __init__(self, model_name: str | None = None, client=None):
        self.model_name = (
            model_name
            or os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        )

        # Client injection makes testing possible without a live server.
        self.client = client if client is not None else ollama.Client()

        cpu = os.cpu_count() or 4
        self.options = {
            "num_thread": int(os.getenv("OLLAMA_THREADS", max(1, cpu - 2))),
            "num_ctx": int(os.getenv("OLLAMA_NUM_CTX", "3072")),
            "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "400")),
            "temperature": 0.2,
        }

    def generate(
        self,
        prompt: str,
        system_instruction: str | None = None
    ) -> str:

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        messages = []

        if system_instruction and system_instruction.strip():
            messages.append({
                "role": "system",
                "content": system_instruction.strip()
            })

        messages.append({
            "role": "user",
            "content": prompt.strip()
        })

        try:
            response = self.client.chat(
                model=self.model_name,
                messages=messages,
                keep_alive="30m",      # avoid reloading the model each call
                options=self.options,
            )

            content = response.message.content

        except Exception as exc:
            raise RuntimeError(
                f"Ollama generation failed. Check that Ollama is "
                f"running and model '{self.model_name}' is available."
            ) from exc

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Ollama returned an empty response.")

        return content.strip()