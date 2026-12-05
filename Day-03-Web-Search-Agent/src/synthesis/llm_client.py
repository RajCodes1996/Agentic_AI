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

    def generate(self, prompt: str, on_token=None) -> str:
        """
        Generate text. If on_token is given, it is called with each
        new piece of text so a UI can show the report as it is written.
        """

        if not isinstance(prompt, str) or not prompt.strip():
            raise LLMClientError("Prompt cannot be empty.")

        provider = settings.LLM_PROVIDER.strip().lower()

        if provider == "ollama":
            return self._generate_ollama(prompt, on_token)

        if provider == "gemini":
            return self._generate_gemini(prompt, on_token)

        if provider == "hybrid":

            try:
                return self._generate_ollama(prompt, on_token)

            except Exception as local_error:

                if not settings.GEMINI_API_KEY:
                    raise LLMProviderError(
                        "Ollama failed and Gemini API key is not configured."
                    ) from local_error

                try:
                    return self._generate_gemini(prompt, on_token)

                except Exception as gemini_error:
                    raise LLMProviderError(
                        "Both Ollama and Gemini failed."
                    ) from gemini_error

        raise LLMProviderError(
            f"Unsupported LLM provider: {provider}"
        )

    def _generate_ollama(self, prompt: str, on_token=None) -> str:

        try:

            if self.ollama_client is None:
                # With streaming, the timeout applies between chunks,
                # so slow-but-working generation does not fail.
                self.ollama_client = ollama.Client(
                    host=settings.OLLAMA_BASE_URL,
                    timeout=getattr(settings, "OLLAMA_TIMEOUT", 180),
                )

            response = self.ollama_client.generate(
                model=settings.OLLAMA_MODEL,
                prompt=prompt,
                stream=True,
                keep_alive=getattr(settings, "OLLAMA_KEEP_ALIVE", "30m"),
                options={
                    "num_ctx": getattr(settings, "OLLAMA_NUM_CTX", 2048),
                    "num_predict": getattr(settings, "OLLAMA_NUM_PREDICT", 350),
                    "num_thread": getattr(settings, "OLLAMA_NUM_THREAD", 2),
                    "temperature": 0.2,
                },
            )

            # Accept both streamed chunks and a single (non-stream) response.
            if isinstance(response, dict) or hasattr(response, "response"):
                chunks = [response]
            else:
                chunks = response

            parts = []

            for chunk in chunks:
                if isinstance(chunk, dict):
                    piece = chunk.get("response")
                else:
                    piece = getattr(chunk, "response", None)

                if piece:
                    parts.append(piece)

                    if on_token:
                        on_token(piece)

            generated_text = "".join(parts)

            if not generated_text.strip():
                raise ValueError("Ollama returned an empty response.")

            return generated_text.strip()

        except Exception as error:
            raise LLMProviderError(
                f"Unable to generate a response using Ollama: {error}"
            ) from error

    def _generate_gemini(self, prompt: str, on_token=None) -> str:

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

            if on_token:
                on_token(generated_text)

            return generated_text.strip()

        except Exception as error:
            raise LLMProviderError(
                f"Unable to generate a response using Gemini: {error}"
            ) from error