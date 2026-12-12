
from config.settings import Settings, settings

from src.llm.ollama_client import OllamaClient, OllamaError
from src.llm.gemini_client import GeminiClient, GeminiError


class LLMError(Exception):
    """Raised when all configured LLM providers fail."""


class LLMClient:
    """Hybrid LLM client with automatic provider fallback."""

    def __init__(
        self,
        config: Settings | None = None,
        ollama_client: OllamaClient | None = None,
        gemini_client: GeminiClient | None = None,
    ):
        self.config = config or settings

        # Optional dependency injection for testing
        self._clients = {
            "ollama": ollama_client,
            "gemini": gemini_client,
        }

    def _get_client(self, provider: str):
        """Initialize and return the requested provider."""

        if self._clients[provider] is not None:
            return self._clients[provider]

        if provider == "ollama":
            client = OllamaClient(
                base_url=self.config.ollama_base_url,
                model=self.config.ollama_model,
                timeout=self.config.request_timeout,
            )

        elif provider == "gemini":
            client = GeminiClient(
                api_key=self.config.gemini_api_key,
                model=self.config.gemini_model,
                timeout=self.config.request_timeout,
            )

        else:
            raise ValueError(
                f"Unsupported provider: {provider}"
            )

        self._clients[provider] = client
        return client

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """Generate a response with automatic fallback."""

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        temperature = (
            self.config.temperature
            if temperature is None
            else temperature
        )

        max_tokens = (
            self.config.max_tokens
            if max_tokens is None
            else max_tokens
        )

        if not 0 <= temperature <= 2:
            raise ValueError(
                "Temperature must be between 0 and 2."
            )

        if max_tokens <= 0:
            raise ValueError(
                "Maximum tokens must be positive."
            )

        primary = self.config.llm_provider
        fallback = self.config.llm_fallback_provider

        try:
            client = self._get_client(primary)

            return client.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            )

        except Exception as primary_error:

            if not fallback:
                raise LLMError(
                    f"Primary provider '{primary}' failed: "
                    f"{primary_error}"
                ) from primary_error

            try:
                client = self._get_client(fallback)

                return client.generate(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )

            except Exception as fallback_error:
                raise LLMError(
                    f"Both LLM providers failed. "
                    f"{primary}: {primary_error}; "
                    f"{fallback}: {fallback_error}"
                ) from fallback_error
