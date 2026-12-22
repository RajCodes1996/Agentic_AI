import re
from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi


class YouTubeTranscriptExtractor:
    def __init__(self, api=None):
        self.api = api if api is not None else YouTubeTranscriptApi()

    @staticmethod
    def extract_video_id(url: str) -> str:
        if not url or not url.strip():
            raise ValueError("YouTube URL cannot be empty.")

        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()
        parts = parsed.path.strip("/").split("/")

        if parsed.scheme not in ("http", "https"):
            raise ValueError("Invalid YouTube URL.")

        if host in ("youtube.com", "www.youtube.com", "m.youtube.com"):
            if parsed.path == "/watch":
                video_id = parse_qs(parsed.query).get("v", [""])[0]
            elif len(parts) == 2 and parts[0] in ("shorts", "embed", "live"):
                video_id = parts[1]
            else:
                video_id = ""

        elif host == "youtu.be":
            video_id = parts[0] if len(parts) == 1 else ""

        else:
            raise ValueError("Invalid YouTube URL.")

        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
            raise ValueError("Invalid YouTube video ID.")

        return video_id

    def fetch(
        self,
        url: str,
        languages: tuple[str, ...] = ("en",)
    ) -> list[dict]:
        video_id = self.extract_video_id(url)

        try:
            transcript = self.api.fetch(
                video_id,
                languages=list(languages)
            )
            return transcript.to_raw_data()

        except Exception as error:
            raise RuntimeError(
                f"Could not retrieve transcript: {error}"
            ) from error