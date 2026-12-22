
import re


class TranscriptProcessor:

    @staticmethod
    def clean(segments: list[dict]) -> str:
        if not segments:
            return ""

        texts = []

        for segment in segments:
            text = segment.get("text", "")

            if not isinstance(text, str):
                continue

            # Remove common transcript noise markers
            text = re.sub(
                r"\[(?:music|applause|laughter|inaudible)\]",
                " ",
                text,
                flags=re.IGNORECASE,
            )

            # Remove musical symbols
            text = re.sub(r"[♪♫♬♩]+", " ", text)

            # Remove empty brackets
            text = re.sub(r"\[\s*\]", " ", text)

            # Normalize whitespace
            text = re.sub(r"\s+", " ", text).strip()

            if text:
                texts.append(text)

        return " ".join(texts)
