
import json
import os
import threading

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

    NUM_CTX = 2048  # warmup and generate must match, or Ollama reloads

    def warmup(self):
        """Load the model in the background so the first run is not cold."""
        def load():
            try:
                requests.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "keep_alive": "30m",
                        "options": {"num_ctx": self.NUM_CTX},
                    },
                    timeout=self.timeout,
                )
            except requests.exceptions.RequestException:
                pass  # generate() reports connection problems

        threading.Thread(target=load, daemon=True).start()

    def generate(
        self,
        prompt,
        system_prompt=None,
        temperature=0.2,
        max_tokens=256,
        on_token=None,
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
            "stream": on_token is not None,
            "keep_alive": "30m",
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "num_ctx": self.NUM_CTX,
            },
        }

        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
                stream=on_token is not None,
            )

            response.raise_for_status()

            if on_token is None:
                result = response.json().get("response", "")
            else:
                result = ""
                for line in response.iter_lines():
                    if not line:
                        continue
                    data = json.loads(line)
                    if data.get("error"):
                        raise RuntimeError(f"Ollama error: {data['error']}")
                    result += data.get("response", "")
                    on_token(result)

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