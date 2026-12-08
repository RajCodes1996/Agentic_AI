import requests

from config import settings


class LLMUnavailableError(RuntimeError):
    """Raised when neither the primary nor fallback LLM is available."""


class LLMClient:
    """
    Provider-independent LLM client.

    Attempts the primary provider first and automatically falls
    back to the secondary provider if the primary fails.
    """

    def __init__(
        self,
        provider=None,
        fallback_provider=None,
        groq_client=None,
        http_session=None,
        timeout=60,
    ):
        self.provider = (
            provider if provider is not None else settings.LLM_PROVIDER
        ).lower()

        if fallback_provider is not None:
            self.fallback_provider = fallback_provider.lower()

        elif provider is not None:
            # When overriding the primary provider, automatically
            # choose the other provider as its fallback.
            self.fallback_provider = (
                "ollama" if self.provider == "groq" else "groq"
            )

        else:
            self.fallback_provider = (
                settings.LLM_FALLBACK_PROVIDER.lower()
            )

        supported = {"groq", "ollama"}

        if self.provider not in supported:
            raise ValueError(
                f"Unsupported LLM provider: {self.provider}"
            )

        if self.fallback_provider not in supported:
            raise ValueError(
                f"Unsupported fallback provider: "
                f"{self.fallback_provider}"
            )

        if self.provider == self.fallback_provider:
            raise ValueError(
                "Primary and fallback providers must be different."
            )

        self.groq_client = groq_client
        self.http_session = http_session or requests
        self.timeout = timeout

        self.last_provider = None
        self.last_error = None
        self.last_attempts = []

    # ==========================================
    # PUBLIC METHOD
    # ==========================================

    def generate(
        self,
        prompt,
        system_prompt=None,
        temperature=0.2,
        max_tokens=1024,
    ):
        """
        Generate a response using the primary provider.

        If the primary provider fails, try the fallback.
        Returns the generated text.
        """

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string.")

        if not isinstance(temperature, (int, float)):
            raise ValueError("Temperature must be numeric.")

        if not 0 <= temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2.")

        if not isinstance(max_tokens, int) or max_tokens <= 0:
            raise ValueError("max_tokens must be a positive integer.")

        self.last_provider = None
        self.last_error = None
        self.last_attempts = []

        providers = [
            self.provider,
            self.fallback_provider,
        ]

        errors = []

        for provider in providers:
            self.last_attempts.append(provider)

            try:
                if provider == "groq":
                    response = self._generate_groq(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens,
                    )

                else:
                    response = self._generate_ollama(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens,
                    )

                if not isinstance(response, str) or not response.strip():
                    raise ValueError("Provider returned an empty response.")

                self.last_provider = provider
                return response.strip()

            except Exception as exc:
                # Keep error details sanitized. Never expose credentials.
                errors.append(
                    f"{provider}: {type(exc).__name__}"
                )

        self.last_error = "; ".join(errors)

        raise LLMUnavailableError(
            "All configured LLM providers failed. "
            f"Attempts: {self.last_error}"
        )

    # ==========================================
    # GROQ PROVIDER
    # ==========================================

    def _generate_groq(
        self,
        prompt,
        system_prompt=None,
        temperature=0.2,
        max_tokens=1024,
    ):
        """Generate a response using the Groq API."""

        if self.groq_client is None:
            if not settings.GROQ_API_KEY:
                raise RuntimeError("Groq API key is not configured.")

            from groq import Groq

            self.groq_client = Groq(
                api_key=settings.GROQ_API_KEY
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

        completion = self.groq_client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
            temperature=temperature,
            max_completion_tokens=max_tokens,
        )

        content = completion.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        return content

    # ==========================================
    # OLLAMA PROVIDER
    # ==========================================

    def _generate_ollama(
        self,
        prompt,
        system_prompt=None,
        temperature=0.2,
        max_tokens=1024,
    ):
        """Generate a response using the local Ollama API."""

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

        url = (
            f"{settings.OLLAMA_BASE_URL.rstrip('/')}"
            "/api/chat"
        )

        payload = {
            "model": settings.OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        response = self.http_session.post(
            url,
            json=payload,
            timeout=self.timeout,
        )

        response.raise_for_status()

        data = response.json()

        content = data.get("message", {}).get("content")

        if not content:
            raise ValueError("Ollama returned an empty response.")

        return content