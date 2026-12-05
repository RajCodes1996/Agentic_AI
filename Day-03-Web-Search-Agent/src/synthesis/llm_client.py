import ollama
from google import genai

from config.settings import settings


class LLMClientError(Exception):
    """Base exception for LLM client failures."""


class LLMProviderError(LLMClientError):
    """Raised when an LLM provider fails."""


class LLMClient:
    """
    Unified client for Ollama, Gemini and hybrid LLM execution.
    """

    def __init__(self, ollama_client=None, gemini_client=None):

        self.ollama_client = ollama_client
        self.gemini_client = gemini_client

    def generate(self, prompt: str) -> str:

        if not isinstance(prompt, str) or not prompt.strip():
            raise LLMClientError("Prompt cannot be empty.")

        provider = settings.LLM_PROVIDER.strip().lower()

        if provider == "ollama":
            return self._generate_ollama(prompt)

        if provider == "gemini":
            return self._generate_gemini(prompt)

        if provider == "hybrid":

            try:
                return self._generate_ollama(prompt)

            except Exception as local_error:

                if not settings.GEMINI_API_KEY:
                    raise LLMProviderError(
                        "Ollama failed and Gemini API key is not configured."
                    ) from local_error

                try:
                    return self._generate_gemini(prompt)

                except Exception as gemini_error:
                    raise LLMProviderError(
                        "Both Ollama and Gemini failed."
                    ) from gemini_error

        raise LLMProviderError(
            f"Unsupported LLM provider: {provider}"
        )

    def _generate_ollama(self, prompt: str) -> str:

        try:

            if self.ollama_client is None:
                # Timeout prevents the UI from hanging indefinitely.
                self.ollama_client = ollama.Client(
                    host=settings.OLLAMA_BASE_URL,
                    timeout=getattr(settings, "OLLAMA_TIMEOUT", 180),
                )

            response = self.ollama_client.generate(
                model=settings.OLLAMA_MODEL,
                prompt=prompt,
                # Keep the model in RAM so later requests skip load time.
                keep_alive=getattr(settings, "OLLAMA_KEEP_ALIVE", "30m"),
                options={
                    # Large enough that the rules at the top of the
                    # prompt are not silently truncated.
                    "num_ctx": getattr(settings, "OLLAMA_NUM_CTX", 4096),
                    # Caps output length: the biggest CPU speed-up.
                    "num_predict": getattr(settings, "OLLAMA_NUM_PREDICT", 700),
                    "temperature": 0.2,
                },
            )

            if isinstance(response, dict):
                generated_text = response.get("response")
            else:
                generated_text = getattr(response, "response", None)

            if not isinstance(generated_text, str) or not generated_text.strip():
                raise ValueError("Ollama returned an empty response.")

            return generated_text.strip()

        except Exception as error:
            raise LLMProviderError(
                f"Unable to generate a response using Ollama: {error}"
            ) from error

    def _generate_gemini(self, prompt: str) -> str:

        try:

            if not settings.GEMINI_API_KEY:
                raise LLMProviderError(
                    "Gemini API key is not configured."
                )

            if self.gemini_client is None:
                self.gemini_client = genai.Client(
                    api_key=settings.GEMINI_API_KEY
                )

            response = self.gemini_client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )

            generated_text = getattr(response, "text", None)

            if not isinstance(generated_text, str) or not generated_text.strip():
                raise ValueError("Gemini returned an empty response.")

            return generated_text.strip()

        except Exception as error:
            raise LLMProviderError(
                f"Unable to generate a response using Gemini: {error}"
            ) from error