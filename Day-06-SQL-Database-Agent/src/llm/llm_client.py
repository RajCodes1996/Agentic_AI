
from config.settings import Settings


class LLMClient:
    """Unified LLM client supporting Ollama, Gemini, and hybrid fallback."""

    VALID_PROVIDERS = {"ollama", "gemini", "hybrid"}

    def __init__(self, provider=None):
        self.provider = (provider or Settings.LLM_PROVIDER).lower()

        if self.provider not in self.VALID_PROVIDERS:
            raise ValueError(
                f"Unsupported LLM provider: {self.provider}"
            )

    def generate(self, prompt: str, system_instruction: str = "") -> str:
        """Generate text using the selected provider."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if self.provider == "ollama":
            return self._generate_with_ollama(prompt, system_instruction)

        if self.provider == "gemini":
            return self._generate_with_gemini(prompt, system_instruction)

        # Hybrid mode: Ollama first, Gemini fallback.
        try:
            return self._generate_with_ollama(prompt, system_instruction)
        except Exception as ollama_error:
            if not Settings.GEMINI_API_KEY:
                raise RuntimeError(
                    "Ollama failed and Gemini API key is not configured."
                ) from ollama_error

            try:
                return self._generate_with_gemini(
                    prompt,
                    system_instruction,
                )
            except Exception as gemini_error:
                raise RuntimeError(
                    "Both Ollama and Gemini generation failed."
                ) from gemini_error

    def _generate_with_ollama(
        self,
        prompt: str,
        system_instruction: str = "",
    ) -> str:
        """Generate a response using the local Ollama model."""

        from ollama import Client

        client = Client(host=Settings.OLLAMA_BASE_URL)

        messages = []

        if system_instruction:
            messages.append({
                "role": "system",
                "content": system_instruction,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        response = client.chat(
            model=Settings.OLLAMA_MODEL,
            messages=messages,
        )

        content = response.message.content

        if not content or not content.strip():
            raise RuntimeError("Ollama returned an empty response.")

        return content.strip()

    def _generate_with_gemini(
        self,
        prompt: str,
        system_instruction: str = "",
    ) -> str:
        """Generate a response using the Gemini API."""

        if not Settings.GEMINI_API_KEY:
            raise ValueError("Gemini API key is not configured.")

        from google import genai

        client = genai.Client(api_key=Settings.GEMINI_API_KEY)

        contents = prompt

        if system_instruction:
            contents = (
                f"System instructions:\n{system_instruction}\n\n"
                f"User request:\n{prompt}"
            )

        response = client.models.generate_content(
            model=Settings.GEMINI_MODEL,
            contents=contents,
        )

        content = response.text

        if not content or not content.strip():
            raise RuntimeError("Gemini returned an empty response.")

        return content.strip()
