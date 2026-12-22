from src.services.transcript_processor import TranscriptProcessor


def test_clean_combines_segments():
    segments = [
        {"text": "Hello world"},
        {"text": "Welcome to the video"}
    ]

    assert TranscriptProcessor.clean(segments) == (
        "Hello world Welcome to the video"
    )


def test_clean_empty_transcript():
    assert TranscriptProcessor.clean([]) == ""


def test_clean_removes_music_symbols():
    segments = [
        {"text": "[♪♪♪]"},
        {"text": "♪ Hello world ♪"}
    ]

    assert TranscriptProcessor.clean(segments) == "Hello world"


def test_clean_removes_noise_markers():
    segments = [
        {"text": "[Music]"},
        {"text": "[Applause]"},
        {"text": "Hello everyone"}
    ]

    assert TranscriptProcessor.clean(segments) == "Hello everyone"


def test_clean_normalizes_whitespace():
    segments = [
        {"text": "Hello\n  world"},
        {"text": "Welcome   back"}
    ]

    assert TranscriptProcessor.clean(segments) == (
        "Hello world Welcome back"
    )


def test_clean_handles_missing_text():
    assert TranscriptProcessor.clean([{}, {"text": None}]) == ""


def test_clean_preserves_spoken_content():
    segments = [
        {"text": "Machine learning uses data."},
        {"text": "Models learn patterns."}
    ]

    assert TranscriptProcessor.clean(segments) == (
        "Machine learning uses data. Models learn patterns."
    )
    