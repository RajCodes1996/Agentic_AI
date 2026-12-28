
import os

import requests
from dotenv import load_dotenv

load_dotenv()


class LLMClient:

    def __init__(self, provider=None):

        selected_provider = (
            provider or os.getenv("LLM_PROVIDER", "ollama")
        ).lower()

        if selected_provider != "ollama":
            raise ValueError(
                "This project currently supports Ollama only."
            )

        self.provider = "ollama"

        self.model = os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:0.5b"
        )

        self.base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        ).rstrip("/")

        self.timeout = 180

    def generate(self, prompt, max_tokens=400):

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not isinstance(max_tokens, int) or max_tokens <= 0:
            raise ValueError(
                "max_tokens must be a positive integer."
            )

        try:

            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt.strip(),
                    "stream": False,
                    "keep_alive": "10m",
                    "options": {
                        "num_ctx": 2048,
                        "num_predict": max_tokens,
                        "temperature": 0.2
                    }
                },
                timeout=self.timeout
            )

            response.raise_for_status()

            result = response.json().get("response", "").strip()

            if not result:
                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            return result

        except requests.RequestException as error:

            raise RuntimeError(
                f"Ollama request failed: {error}"
            ) from error