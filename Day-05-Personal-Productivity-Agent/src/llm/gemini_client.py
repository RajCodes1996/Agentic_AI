
from google import genai
from google.genai import types


class GeminiError(Exception):
    """Raised when Gemini communication fails."""


class GeminiClient:
    """Client for communicating with Google's Gemini API."""

    def __init__(
        self,
        api_key: str,
        model: str,
        timeout: int = 60,
    ):
        if not api_key:
            raise ValueError("Gemini API key is required.")

        if not model:
            raise ValueError("Gemini model is required.")

        self.model = model
        self.timeout = timeout

        try:
            self.client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(
                    timeout=timeout * 1000
                ),
            )

        except Exception as exc:
            raise GeminiError(
                f"Failed to initialize Gemini client: {exc}"
            ) from exc

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 2048,
    ) -> str:
        """Generate a response using Gemini."""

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

        try:
            config = types.GenerateContentConfig(
                system_instruction=system_prompt or None,
                temperature=temperature,
                max_output_tokens=max_tokens,
            )

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config,
            )

            content = response.text

            if not isinstance(content, str) or not content.strip():
                raise GeminiError(
                    "Gemini returned an empty or invalid response."
                )

            return content.strip()

        except GeminiError:
            raise

        except Exception as exc:
            raise GeminiError(
                f"Gemini request failed: {exc}"
            ) from exc
