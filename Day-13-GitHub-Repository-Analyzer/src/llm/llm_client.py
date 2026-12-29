
import os

import requests


class LLMClient:

    def __init__(
        self,
        base_url=None,
        model=None,
        timeout=180,
        session=None
    ):
        self.base_url = (
            base_url
            or os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            )
        ).rstrip("/")

        self.model = (
            model
            or os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
        )

        self.timeout = timeout
        self.session = session or requests.Session()

    def generate(
        self,
        prompt,
        system_prompt=None,
        max_tokens=500,
        temperature=0.2
    ):
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not isinstance(max_tokens, int) or max_tokens <= 0:
            raise ValueError("max_tokens must be a positive integer.")

        if not isinstance(temperature, (int, float)):
            raise ValueError("Temperature must be numeric.")

        if not 0 <= temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2.")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "num_ctx": 2048,
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }

        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()

        except requests.RequestException as error:
            raise RuntimeError(
                f"Ollama request failed: {error}"
            ) from error

        except ValueError as error:
            raise RuntimeError(
                "Ollama returned an invalid JSON response."
            ) from error

        result = data.get("response")

        if not isinstance(result, str) or not result.strip():
            raise RuntimeError(
                "Ollama returned an empty analysis response."
            )

        return result.strip()