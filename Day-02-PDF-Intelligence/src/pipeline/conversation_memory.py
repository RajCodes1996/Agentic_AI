import re
from collections import deque

_CITATION_RE = re.compile(r"\s*\[Page\s+\d+\]")

# Words that signal the question is about the PDF itself, not the chat.
_DOC_WORDS = {
    "pdf", "document", "doc", "file", "paper", "page", "chapter",
    "section", "report", "text", "slide",
}

_META_PATTERNS = [re.compile(p) for p in (
    r"\b(last|previous|prior|earlier|recent)\s+"
    r"(topics?|questions?|queries|answers?|things?)\b",
    r"\bwhat\s+(did|have)\s+(i|we)\s+"
    r"(ask|asked|discuss|discussed|talk|talked|cover|covered|say|said)\b",
    r"\bwhat\s+(were|are)\s+we\s+(talking|discussing)\b",
    r"\b(recap|summari[sz]e)\s+(our|this|the)\s+(chat|conversation|discussion)\b",
    r"\b(chat|conversation)\s+history\b",
)]

_FOLLOWUP_TOKENS = {
    "it", "its", "they", "them", "their", "this", "that", "these", "those",
    "he", "she", "his", "her", "more", "also", "another", "other", "same",
    "above", "previous", "next", "one", "ones", "then", "former", "latter",
}
_FOLLOWUP_STARTS = (
    "and ", "also ", "what about", "how about", "why", "how so", "explain",
    "elaborate", "expand", "tell me more", "go on", "continue", "more",
    "can you explain", "give an example", "example",
)


def _normalize(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9\s]", " ", text.lower()).split())


def _shorten(text: str, limit: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


class ConversationMemory:
    """Short-term memory: remembers only the last `max_turns` Q&A pairs."""

    def __init__(self, max_turns: int = 2):
        self.turns: deque = deque(maxlen=max_turns)

    def add(self, question: str, answer: str) -> None:
        self.turns.append({
            "question": question.strip(),
            "answer": _CITATION_RE.sub("", answer).strip(),
        })

    def clear(self) -> None:
        self.turns.clear()

    # -- questions about the conversation itself ----------------------
    def is_meta_question(self, question: str) -> bool:
        normalized = _normalize(question)

        if set(normalized.split()) & _DOC_WORDS:
            return False

        return any(p.search(normalized) for p in _META_PATTERNS)

    def meta_answer(self) -> str:
        if not self.turns:
            return (
                "We haven't discussed anything yet. "
                "Ask me a question about your PDF."
            )

        recent = list(self.turns)[::-1]          # most recent first

        def line(turn):
            first_sentence = re.split(r"(?<=[.!?])\s", turn["answer"], 1)[0]
            return (
                f"**{_shorten(turn['question'], 100)}** — "
                f"{_shorten(first_sentence, 120)}"
            )

        if len(recent) == 1:
            return f"The last topic was: {line(recent[0])}"

        return (
            f"The last {len(recent)} topics were:\n"
            + "\n".join(
                f"{i}. {line(t)}" + (" (most recent)" if i == 1 else "")
                for i, t in enumerate(recent, start=1)
            )
        )

    # -- follow-up questions ("what about its grade?") ----------------
    def is_followup(self, question: str) -> bool:
        if not self.turns:
            return False

        normalized = _normalize(question)
        words = normalized.split()

        if not words or len(words) > 7:
            return False                          # long = self-contained

        return (
            normalized.startswith(_FOLLOWUP_STARTS)
            or bool(set(words) & _FOLLOWUP_TOKENS)
        )

    def retrieval_query(self, question: str) -> str:
        """Add the previous question so search knows what 'it' refers to."""
        return f"{question} (context: {self.turns[-1]['question']})"

    def context(self) -> str:
        last = self.turns[-1]
        return (
            f"Q: {_shorten(last['question'], 150)}\n"
            f"A: {_shorten(last['answer'], 200)}"
        )