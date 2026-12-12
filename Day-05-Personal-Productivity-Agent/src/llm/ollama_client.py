
import requests


class OllamaError(Exception):
    """Raised when Ollama communication fails."""


class OllamaClient:
    """Client for communicating with a local Ollama model."""

    def __init__(
        self,
        base_url: str,
        model: str,
        timeout: int = 60,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 2048,
    ) -> str:
        """Generate a response using Ollama."""

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not 0 <= temperature <= 2:
            raise ValueError(
                "Temperature must be between 0 and 2."
            )

        if max_tokens <= 0:
            raise ValueError(
                "Maximum tokens must be positive."
            )

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

            result = response.json()

            content = result.get("message", {}).get("content")

            if not isinstance(content, str) or not content.strip():
                raise OllamaError(
                    "Ollama returned an empty or invalid response."
                )

            return content.strip()

        except requests.exceptions.RequestException as exc:
            raise OllamaError(
                f"Ollama request failed: {exc}"
            ) from exc

        except (ValueError, AttributeError, TypeError) as exc:
            raise OllamaError(
                f"Invalid Ollama response: {exc}"
            ) from exc
