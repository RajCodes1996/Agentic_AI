
import os
import requests

from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    """Reusable Ollama client for the Multi-Agent Orchestrator."""

    def __init__(
        self,
        model=None,
        base_url=None,
        timeout=180,
    ):
        self.model = (
            model
            if model is not None
            else os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
        )

        self.base_url = (
            base_url
            or os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434",
            )
        ).rstrip("/")

        self.timeout = timeout

        if not isinstance(self.model, str) or not self.model.strip():
            raise ValueError("Model name cannot be empty.")

        if not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ValueError("Timeout must be positive.")

    def generate(
        self,
        prompt,
        system_prompt=None,
        temperature=0.2,
        max_tokens=2048,
    ):
        """Generate a response using Ollama."""

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not isinstance(temperature, (int, float)):
            raise ValueError("Temperature must be numeric.")

        if not 0 <= temperature <= 2:
            raise ValueError(
                "Temperature must be between 0 and 2."
            )

        if (
            not isinstance(max_tokens, int)
            or isinstance(max_tokens, bool)
            or max_tokens <= 0
        ):
            raise ValueError(
                "max_tokens must be a positive integer."
            )

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

            data = response.json()

            result = data.get("response", "")

            if not isinstance(result, str) or not result.strip():
                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            return result.strip()

        except requests.exceptions.Timeout as exc:
            raise RuntimeError(
                "Ollama request timed out."
            ) from exc

        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError(
                "Could not connect to Ollama. "
                "Make sure Ollama is running."
            ) from exc

        except requests.exceptions.RequestException as exc:
            raise RuntimeError(
                f"Ollama API request failed: {exc}"
            ) from exc

        except (ValueError, TypeError) as exc:
            raise RuntimeError(
                "Ollama returned an invalid response."
            ) from exc