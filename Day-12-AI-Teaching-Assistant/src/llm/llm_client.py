
import os
import requests

from dotenv import load_dotenv


load_dotenv()


class LLMClient:

    def __init__(self, provider=None):

        self.provider = (
            provider
            or os.getenv("LLM_PROVIDER", "ollama")
        ).lower()

        if self.provider != "ollama":
            raise ValueError("Only Ollama provider is supported.")

        self.model = os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:0.5b"
        )

        self.base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        ).rstrip("/")

    def generate(self, prompt, max_tokens=500):

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not isinstance(max_tokens, int) or max_tokens <= 0:
            raise ValueError("max_tokens must be a positive integer.")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "num_ctx": 2048,
                "num_predict": max_tokens,
                "temperature": 0.2
            }
        }

        try:

            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=180
            )

            response.raise_for_status()

            result = response.json().get("response", "")

            if not result.strip():
                raise RuntimeError("Ollama returned an empty response.")

            return result.strip()

        except requests.RequestException as error:
            raise RuntimeError(
                f"Ollama request failed: {error}"
            ) from error