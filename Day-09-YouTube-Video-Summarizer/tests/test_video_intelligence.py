
import pytest
from unittest.mock import patch

from src.services.video_intelligence import VideoIntelligenceService


@patch("src.services.video_intelligence.TranscriptSummarizer")
@patch("src.services.video_intelligence.TranscriptProcessor")
@patch("src.services.video_intelligence.YouTubeTranscriptExtractor")
def test_analyze_video_success(
    mock_extractor,
    mock_processor,
    mock_summarizer
):
    mock_extractor.return_value.fetch.return_value = [
        {"text": "Raw transcript text"}
    ]

    mock_processor.return_value.clean.return_value = "Cleaned transcript"

    mock_summarizer.return_value.summarize.return_value = "Generated summary"

    service = VideoIntelligenceService()

    result = service.analyze_video(
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )

    assert result["status"] == "success"
    assert result["transcript"] == "Cleaned transcript"
    assert result["summary"] == "Generated summary"

    mock_processor.return_value.clean.assert_called_once()
    mock_summarizer.return_value.summarize.assert_called_once_with(
        "Cleaned transcript"
    )


def test_analyze_video_empty_url():
    service = VideoIntelligenceService()

    with pytest.raises(ValueError, match="YouTube URL cannot be empty"):
        service.analyze_video("")


@patch("src.services.video_intelligence.TranscriptSummarizer")
@patch("src.services.video_intelligence.TranscriptProcessor")
@patch("src.services.video_intelligence.YouTubeTranscriptExtractor")
def test_analyze_video_no_transcript(
    mock_extractor,
    mock_processor,
    mock_summarizer
):
    mock_extractor.return_value.fetch.return_value = []

    service = VideoIntelligenceService()

    with pytest.raises(ValueError, match="No transcript available"):
        service.analyze_video(
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        )

    mock_processor.return_value.clean.assert_not_called()


@patch("src.services.video_intelligence.TranscriptSummarizer")
@patch("src.services.video_intelligence.TranscriptProcessor")
@patch("src.services.video_intelligence.YouTubeTranscriptExtractor")
def test_analyze_video_empty_processed_transcript(
    mock_extractor,
    mock_processor,
    mock_summarizer
):
    mock_extractor.return_value.fetch.return_value = [
        {"text": "Raw transcript"}
    ]

    # Simulate whitespace-only cleaned output
    mock_processor.return_value.clean.return_value = " "

    service = VideoIntelligenceService()

    with pytest.raises(
        ValueError,
        match="Transcript processing produced empty output"
    ):
        service.analyze_video(
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        )

    mock_summarizer.return_value.summarize.assert_not_called()
