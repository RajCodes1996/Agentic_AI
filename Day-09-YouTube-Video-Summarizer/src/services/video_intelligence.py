
from src.services.youtube_transcript import YouTubeTranscriptExtractor
from src.services.transcript_processor import TranscriptProcessor
from src.services.summarizer import TranscriptSummarizer


class VideoIntelligenceService:

    def __init__(self, provider="ollama"):
        self.transcript_extractor = YouTubeTranscriptExtractor()
        self.transcript_processor = TranscriptProcessor()
        self.summarizer = TranscriptSummarizer(provider=provider)

    def analyze_video(self, youtube_url):

        if not youtube_url or not youtube_url.strip():
            raise ValueError("YouTube URL cannot be empty.")

        # Step 1: Extract transcript
        raw_transcript = self.transcript_extractor.fetch(youtube_url)

        if not raw_transcript:
            raise ValueError("No transcript available for this video.")

        # Step 2: Clean transcript segments
        cleaned_transcript = self.transcript_processor.clean(raw_transcript)

        if not isinstance(cleaned_transcript, str) or not cleaned_transcript.strip():
            raise ValueError("Transcript processing produced empty output.")

        # Step 3: Generate summary
        summary = self.summarizer.summarize(cleaned_transcript)

        return {
            "youtube_url": youtube_url,
            "transcript": cleaned_transcript,
            "summary": summary,
            "status": "success",
        }
