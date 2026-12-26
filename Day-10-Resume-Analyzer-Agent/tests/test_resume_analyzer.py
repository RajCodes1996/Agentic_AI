
import pytest
from unittest.mock import MagicMock, patch

from src.services.resume_analyzer import ResumeAnalyzer


def test_analyze_resume_success():

    with patch(
        "src.services.resume_analyzer.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()
        mock_client.generate.return_value = (
            "Resume analysis completed successfully."
        )
        mock_llm.return_value = mock_client

        analyzer = ResumeAnalyzer(provider="groq")

        result = analyzer.analyze(
            resume_text="Python developer with 3 years of experience.",
            job_description="Looking for a Python developer."
        )

        assert result == "Resume analysis completed successfully."
        mock_client.generate.assert_called_once()


def test_empty_resume_rejected():

    analyzer = ResumeAnalyzer.__new__(ResumeAnalyzer)

    with pytest.raises(
        ValueError,
        match="Resume text cannot be empty"
    ):
        analyzer.analyze("")


def test_whitespace_resume_rejected():

    analyzer = ResumeAnalyzer.__new__(ResumeAnalyzer)

    with pytest.raises(
        ValueError,
        match="Resume text cannot be empty"
    ):
        analyzer.analyze("   ")


def test_analyze_without_job_description():

    with patch(
        "src.services.resume_analyzer.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()
        mock_client.generate.return_value = "General resume assessment."
        mock_llm.return_value = mock_client

        analyzer = ResumeAnalyzer(provider="ollama")

        result = analyzer.analyze(
            resume_text="Experienced software engineer."
        )

        assert result == "General resume assessment."

        prompt = mock_client.generate.call_args[0][0]

        assert "No specific job description provided." in prompt


def test_job_description_included_in_prompt():

    with patch(
        "src.services.resume_analyzer.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()
        mock_client.generate.return_value = "Analysis completed."
        mock_llm.return_value = mock_client

        analyzer = ResumeAnalyzer(provider="groq")

        analyzer.analyze(
            resume_text="Python developer.",
            job_description="Must know Python and Django."
        )

        prompt = mock_client.generate.call_args[0][0]

        assert "Must know Python and Django." in prompt


def test_llm_failure_propagated():

    with patch(
        "src.services.resume_analyzer.LLMClient"
    ) as mock_llm:

        mock_client = MagicMock()
        mock_client.generate.side_effect = RuntimeError(
            "Groq request failed."
        )
        mock_llm.return_value = mock_client

        analyzer = ResumeAnalyzer(provider="groq")

        with pytest.raises(
            RuntimeError,
            match="Groq request failed"
        ):
            analyzer.analyze(
                resume_text="Python developer."
            )
