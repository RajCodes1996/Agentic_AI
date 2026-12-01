from abc import ABC, abstractmethod


class BaseLLM(ABC):
    """Abstract base class for LLM providers."""

    # Max characters of document text the provider can handle comfortably
    # in one prompt. Slow local models override this with a smaller value.
    max_context_chars: int = 12000

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_instruction: str | None = None,
    ) -> str:
        """Generate a text response for the given prompt."""