import os
import requests
from dotenv import load_dotenv

load_dotenv()


class LLMClient:

    def __init__(self, provider=None):

        self.provider = (
            provider or os.getenv("LLM_PROVIDER", "ollama")
        ).lower()

        if self.provider not in ["groq", "ollama"]:
            raise ValueError(
                f"Unsupported LLM provider: {self.provider}"
            )

        self.groq_api_key = os.getenv("GROQ_API_KEY")

        self.groq_model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        )

        self.ollama_model = os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:0.5b"
        )

        self.ollama_base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        ).rstrip("/")

        if self.provider == "groq" and not self.groq_api_key:
            raise ValueError("GROQ_API_KEY is missing.")

    def generate(self, prompt, max_tokens=600):

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not isinstance(max_tokens, int) or max_tokens <= 0:
            raise ValueError("max_tokens must be a positive integer.")

        try:

            if self.provider == "groq":

                response = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.groq_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.groq_model,
                        "messages": [
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        "temperature": 0.2,
                        "max_tokens": max_tokens,
                        "reasoning_effort": "low"
                    },
                    timeout=120
                )

                if response.status_code == 429:
                    try:
                        error_details = response.json().get("error", {})
                        error_message = error_details.get(
                            "message",
                            response.text
                        )
                    except ValueError:
                        error_message = response.text

                    retry_after = response.headers.get(
                        "retry-after",
                        "Not provided"
                    )

                    raise RuntimeError(
                        f"Groq rate limit exceeded: {error_message}. "
                        f"Retry-After: {retry_after}"
                    )

                response.raise_for_status()

                data = response.json()

                choices = data.get("choices", [])

                if not choices:
                    raise RuntimeError(
                        f"Groq returned no choices. Response: {data}"
                    )

                message = choices[0].get("message", {})

                result = message.get("content") or ""

                if not result.strip():
                    finish_reason = choices[0].get("finish_reason")

                    raise RuntimeError(
                        "Groq returned empty content. "
                        f"Finish reason: {finish_reason}. "
                        f"Response details: {data}"
                    )

                result = result.strip()

            else:

                response = requests.post(
                    f"{self.ollama_base_url}/api/generate",
                    json={
                        "model": self.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "keep_alive": "10m",
                        "options": {
                            "num_ctx": 2048,
                            "num_predict": max_tokens,
                            "temperature": 0.2
                        }
                    },
                    timeout=180
                )

                response.raise_for_status()

                result = response.json().get(
                    "response", ""
                ).strip()

            if not result:
                raise ValueError("LLM returned an empty response.")

            return result

        except requests.RequestException as error:

            raise RuntimeError(
                f"{self.provider.upper()} request failed: {error}"
            ) from error

        except (ValueError, RuntimeError):
            raise

        except Exception as error:

            raise RuntimeError(
                f"LLM generation failed: {error}"
            ) from error