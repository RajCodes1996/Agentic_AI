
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

    def generate(self, prompt):

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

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
                        "max_tokens": 1500
                    },
                    timeout=120
                )

                response.raise_for_status()

                result = (
                    response.json()
                    .get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )

            else:

                response = requests.post(
                    f"{self.ollama_base_url}/api/generate",
                    json={
                        "model": self.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "keep_alive": "10m",
                        "options": {
                            "num_ctx": 4096,
                            "num_predict": 1500,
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
