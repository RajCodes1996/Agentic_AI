import pytest
from unittest.mock import Mock

from src.services.youtube_transcript import YouTubeTranscriptExtractor

@pytest.fixture
def api():
    return Mock()

@pytest.fixture
def extractor(api):
    return YouTubeTranscriptExtractor(api=api)

@pytest.mark.parametrize("url", [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/dQw4w9WgXcQ",
    "https://www.youtube.com/shorts/dQw4w9WgXcQ",
    "https://www.youtube.com/embed/dQw4w9WgXcQ",
    "https://www.youtube.com/live/dQw4w9WgXcQ",
])
def test_valid_urls(extractor, url):
    assert extractor.extract_video_id(url) == "dQw4w9WgXcQ"

@pytest.mark.parametrize("url", [
    "",
    "   ",
    "https://example.com/watch?v=dQw4w9WgXcQ",
    "https://youtube.com/watch?v=invalid",
    "https://youtube.com.evil.com/watch?v=dQw4w9WgXcQ",
])
def test_invalid_urls(extractor, url):
    with pytest.raises(ValueError):
        extractor.extract_video_id(url)

def test_fetch_transcript(extractor, api):
    raw_data = [
        {"text": "Hello everyone.", "start": 0.0, "duration": 2.5},
        {"text": "Today we learn Python.", "start": 2.5, "duration": 3.0}
    ]

    api.fetch.return_value.to_raw_data.return_value = raw_data

    result = extractor.fetch(
        "https://youtu.be/dQw4w9WgXcQ"
    )

    assert result == raw_data
    api.fetch.assert_called_once_with(
        "dQw4w9WgXcQ",
        languages=["en"]
    )

def test_fetch_custom_language(extractor, api):
    api.fetch.return_value.to_raw_data.return_value = []

    extractor.fetch(
        "https://youtu.be/dQw4w9WgXcQ",
        languages=("hi", "en")
    )

    api.fetch.assert_called_once_with(
        "dQw4w9WgXcQ",
        languages=["hi", "en"]
    )

def test_transcript_unavailable(extractor, api):
    api.fetch.side_effect = RuntimeError("Transcript unavailable")

    with pytest.raises(RuntimeError, match="Transcript unavailable"):
        extractor.fetch("https://youtu.be/dQw4w9WgXcQ")

def test_invalid_url_does_not_call_api(extractor, api):
    with pytest.raises(ValueError):
        extractor.fetch("invalid")

    api.fetch.assert_not_called()