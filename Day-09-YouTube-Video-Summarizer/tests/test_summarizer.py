
import pytest
from unittest.mock import patch

from src.services.summarizer import TranscriptSummarizer


@patch("src.services.summarizer.LLMClient")
def test_summarize_success(mock_llm):

    mock_instance = mock_llm.return_value
    mock_instance.generate.return_value = "Summary generated."

    summarizer = TranscriptSummarizer()
    result = summarizer.summarize("Python is a programming language.")

    assert result == "Summary generated."
    mock_instance.generate.assert_called_once()


@patch("src.services.summarizer.LLMClient")
def test_summarize_empty_transcript(mock_llm):

    summarizer = TranscriptSummarizer()

    with pytest.raises(ValueError, match="Transcript cannot be empty"):
        summarizer.summarize("")


@patch("src.services.summarizer.LLMClient")
def test_summarize_whitespace_transcript(mock_llm):

    summarizer = TranscriptSummarizer()

    with pytest.raises(ValueError, match="Transcript cannot be empty"):
        summarizer.summarize("   ")


@patch("src.services.summarizer.LLMClient")
def test_summarize_includes_system_prompt(mock_llm):

    mock_instance = mock_llm.return_value
    mock_instance.generate.return_value = "Summary generated."

    summarizer = TranscriptSummarizer()
    summarizer.summarize("Python is a programming language.")

    args, kwargs = mock_instance.generate.call_args

    assert "Python is a programming language." in args[0]
    assert "expert YouTube video summarizer" in args[0]
    assert kwargs == {}
