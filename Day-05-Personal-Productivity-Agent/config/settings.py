
import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Central configuration for the Personal Productivity Agent."""

    # LLM Provider
    llm_provider: str
    llm_fallback_provider: str | None

    # Ollama
    ollama_base_url: str
    ollama_model: str

    # Gemini
    gemini_api_key: str | None
    gemini_model: str

    # Generation settings
    temperature: float
    max_tokens: int
    request_timeout: int

    @classmethod
    def from_env(cls):
        """Load and validate settings from environment variables."""

        provider = os.getenv(
            "LLM_PROVIDER", "ollama"
        ).strip().lower()

        fallback = os.getenv(
            "LLM_FALLBACK_PROVIDER", "gemini"
        ).strip().lower() or None

        valid_providers = {"ollama", "gemini"}

        if provider not in valid_providers:
            raise ValueError(
                f"Unsupported LLM provider: {provider}"
            )

        if fallback and fallback not in valid_providers:
            raise ValueError(
                f"Unsupported fallback provider: {fallback}"
            )

        if fallback == provider:
            raise ValueError(
                "Primary and fallback providers must differ."
            )

        try:
            temperature = float(
                os.getenv("LLM_TEMPERATURE", "0.3")
            )

            max_tokens = int(
                os.getenv("LLM_MAX_TOKENS", "2048")
            )

            timeout = int(
                os.getenv("LLM_REQUEST_TIMEOUT", "60")
            )

        except ValueError as exc:
            raise ValueError(
                "Invalid numeric LLM configuration."
            ) from exc

        if not 0 <= temperature <= 2:
            raise ValueError(
                "Temperature must be between 0 and 2."
            )

        if max_tokens <= 0 or timeout <= 0:
            raise ValueError(
                "Maximum tokens and timeout must be positive."
            )

        return cls(
            llm_provider=provider,
            llm_fallback_provider=fallback,

            ollama_base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            ).rstrip("/"),

            ollama_model=os.getenv(
                "OLLAMA_MODEL",
                "llama3.2:3b"
            ),

            gemini_api_key=os.getenv(
                "GEMINI_API_KEY"
            ) or None,

            gemini_model=os.getenv(
                "GEMINI_MODEL",
                "gemini-2.5-flash"
            ),

            temperature=temperature,
            max_tokens=max_tokens,
            request_timeout=timeout,
        )


# Shared application settings
settings = Settings.from_env()
