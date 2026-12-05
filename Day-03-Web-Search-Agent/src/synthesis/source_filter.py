import re


class SourceQualityFilter:
    """Detects blocked, empty, too-short and commercial sales pages."""

    MIN_CHARS = 150
    MIN_WORDS = 25

    # A page matching this many distinct sales phrases is treated as a
    # commercial page (e.g. essay or thesis writing services).
    COMMERCIAL_THRESHOLD = 3
    COMMERCIAL_SCAN_CHARS = 5000

    BLOCK_PATTERN = re.compile(
        r"(one moment, please|just a moment|access denied|"
        r"enable javascript|verify you are|captcha|"
        r"attention required|403 forbidden|are you a robot|"
        r"checking your browser)",
        re.IGNORECASE,
    )

    COMMERCIAL_PATTERNS = [
        re.compile(p, re.IGNORECASE)
        for p in (
            r"place your order|order now|buy now",
            r"satisfied (and happy )?(clients|customers)",
            r"100% (original|plagiarism|confidential)",
            r"plagiari[sz]m[- ]free|we do not plagiari[sz]e",
            r"money[- ]back",
            r"(hire|contact) our (experts|team|writers)",
            r"our (team of )?(professional|expert) (writers|experts|team)",
            r"(essay|thesis|dissertation|assignment|homework)"
            r" (writing )?(help|service)",
            r"(free|get a) quote",
            r"limited[- ]time (offer|discount)|special discount",
        )
    ]

    @classmethod
    def is_blocked(cls, text) -> bool:
        return bool(text) and bool(cls.BLOCK_PATTERN.search(text))

    @classmethod
    def is_commercial(cls, title, content) -> bool:
        text = f"{title or ''} {(content or '')[:cls.COMMERCIAL_SCAN_CHARS]}"
        hits = sum(1 for p in cls.COMMERCIAL_PATTERNS if p.search(text))
        return hits >= cls.COMMERCIAL_THRESHOLD

    @classmethod
    def reason_rejected(cls, title, content):
        """Return a rejection reason, or None if the source is usable."""

        title = title or ""
        content = (content or "").strip()

        if cls.is_blocked(title):
            return "blocked or placeholder page title"

        if len(content) < cls.MIN_CHARS or len(content.split()) < cls.MIN_WORDS:
            return "content too short"

        if cls.is_blocked(content[:300]):
            return "blocked or placeholder page content"

        if cls.is_commercial(title, content):
            return "commercial or sales page"

        return None

    @classmethod
    def filter(cls, results):
        """Split results into (kept, [(rejected_result, reason), ...])."""

        kept, rejected = [], []

        for result in results:
            reason = cls.reason_rejected(
                getattr(result, "title", ""),
                getattr(result, "content", ""),
            )

            # The pipeline falls back to the search snippet when a full
            # page is commercial; that snippet is still sales content.
            if not reason and "commercial" in str(
                getattr(result, "extraction_error", "") or ""
            ).lower():
                reason = "commercial or sales page"

            if reason:
                rejected.append((result, reason))
            else:
                kept.append(result)

        return kept, rejected