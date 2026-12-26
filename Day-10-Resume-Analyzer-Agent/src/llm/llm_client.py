import json
import os
import requests
from dotenv import load_dotenv


load_dotenv()


class LLMClient:

    # Reuse HTTP connections across instances
    session = requests.Session()

    def __init__(self, provider=None):

        self.provider = (
            provider or os.getenv("LLM_PROVIDER", "ollama")
        ).lower()

        if self.provider not in ["ollama", "groq"]:
            raise ValueError(
                f"Unsupported LLM provider: {self.provider}"
            )

        self.ollama_model = os.getenv(
            "OLLAMA_MODEL", "qwen2.5:0.5b"
        )

        self.ollama_base_url = os.getenv(
            "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
        ).rstrip("/")

        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.groq_model = os.getenv(
            "GROQ_MODEL", "openai/gpt-oss-120b"
        )

        if self.provider == "groq" and not self.groq_api_key:
            raise ValueError("GROQ_API_KEY is missing.")

    def _ollama_payload(self, prompt, stream):

        return {
            "model": self.ollama_model,
            "prompt": prompt,
            "stream": stream,
            "keep_alive": "30m",
            # Keep num_ctx identical everywhere, or Ollama reloads the model
            "options": {
                "num_ctx": 2048,
                "num_predict": 200,
                "temperature": 0.2,
                "repeat_penalty": 1.15,
            },
        }

    def warm_up(self):
        """Load the model before the first request."""

        if self.provider != "ollama":
            return

        payload = self._ollama_payload("", False)

        try:
            self.session.post(
                f"{self.ollama_base_url}/api/generate",
                json=payload,
                timeout=180,
            )
        except requests.RequestException:
            pass  # generate() reports real errors

    def generate_stream(self, prompt):
        """Yield text as it is produced (Groq yields one full chunk)."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if self.provider != "ollama":
            yield self.generate(prompt)
            return

        try:
            with self.session.post(
                f"{self.ollama_base_url}/api/generate",
                json=self._ollama_payload(prompt, True),
                stream=True,
                timeout=180,
            ) as response:

                response.raise_for_status()
                received = False

                for line in response.iter_lines():
                    if not line:
                        continue

                    data = json.loads(line)

                    if data.get("error"):
                        raise RuntimeError(f"OLLAMA error: {data['error']}")

                    chunk = data.get("response", "")

                    if chunk:
                        received = True
                        yield chunk

                if not received:
                    raise ValueError("LLM returned an empty response.")

        except requests.RequestException as error:
            raise RuntimeError(f"OLLAMA request failed: {error}") from error

    def generate(self, prompt):

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:

            if self.provider == "ollama":

                response = self.session.post(
                    f"{self.ollama_base_url}/api/generate",
                    json=self._ollama_payload(prompt, False),
                    timeout=180,
                )

                response.raise_for_status()

                result = response.json().get(
                    "response", ""
                ).strip()

            else:

                response = self.session.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.groq_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.groq_model,
                        "messages": [
                            {
                                "role": "user",
                                "content": prompt,
                            }
                        ],
                        "stream": False,
                    },
                    timeout=120,
                )

                response.raise_for_status()

                result = (
                    response.json()
                    .get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )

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