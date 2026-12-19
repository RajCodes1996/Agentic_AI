
import os

from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    """Unified LLM client supporting Gemini and Ollama."""

    def __init__(self, provider=None):

        self.provider = (
            provider or os.getenv("LLM_PROVIDER", "gemini")
        ).strip().lower()

        self.gemini_model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        self.ollama_model = os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:0.5b"
        )

        self.ollama_base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        )

        self.client = None

        if self.provider == "gemini":
            self._initialize_gemini()

        elif self.provider == "ollama":
            self._initialize_ollama()

        else:
            raise ValueError(
                f"Unsupported LLM provider: {self.provider}. "
                "Choose 'gemini' or 'ollama'."
            )

    def _initialize_gemini(self):
        """Initialize Google Gemini client."""

        from google import genai

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from your .env file."
            )

        self.client = genai.Client(api_key=api_key)

    def _initialize_ollama(self):
        """Initialize local Ollama client."""

        import ollama

        self.client = ollama.Client(
            host=self.ollama_base_url
        )

    def generate(self, prompt: str) -> str:
        """
        Generate text using the selected LLM provider.

        Args:
            prompt: Input prompt for the language model.

        Returns:
            Generated text response.
        """

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:

            if self.provider == "gemini":

                response = self.client.models.generate_content(
                    model=self.gemini_model,
                    contents=prompt
                )

                result = response.text

            elif self.provider == "ollama":

                response = self.client.generate(
                    model=self.ollama_model,
                    prompt=prompt
                )

                if isinstance(response, dict):
                    result = response.get("response", "")
                else:
                    result = response.response

            else:
                raise ValueError("Invalid LLM provider.")

            if not result or not result.strip():
                raise RuntimeError(
                    "The LLM returned an empty response."
                )

            return result.strip()

        except Exception as error:
            raise RuntimeError(
                f"{self.provider.upper()} generation failed: {error}"
            ) from error
