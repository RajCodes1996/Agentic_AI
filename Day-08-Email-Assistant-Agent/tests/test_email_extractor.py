import json
import pytest
from unittest.mock import Mock

from src.services.email_extractor import EmailExtractor
from src.schemas.email_schemas import EmailExtractionOutput


@pytest.fixture
def llm_client():
    return Mock()


@pytest.fixture
def extractor(llm_client):
    return EmailExtractor(llm_client)


@pytest.fixture
def valid_extraction():
    return {
        "sender": "Alex",
        "recipients": ["Sam"],
        "mentioned_names": ["Alex", "Sam"],
        "mentioned_dates": ["June 10"],
        "deadlines": ["June 10"],
        "action_items": ["Submit the report"],
        "key_details": ["Project review"]
    }


def test_successful_extraction(
    extractor, llm_client, valid_extraction
):
    llm_client.generate.return_value = json.dumps(valid_extraction)

    result = extractor.extract(
        "From Alex to Sam: Submit the project review "
        "report by June 10."
    )

    assert isinstance(result, EmailExtractionOutput)
    assert result.sender == "Alex"
    assert result.recipients == ["Sam"]
    assert result.deadlines == ["June 10"]
    assert result.action_items == ["Submit the report"]


def test_empty_email_rejected(extractor):
    with pytest.raises(ValueError):
        extractor.extract("")


def test_whitespace_email_rejected(extractor):
    with pytest.raises(ValueError):
        extractor.extract("   ")


def test_invalid_json_rejected(extractor, llm_client):
    llm_client.generate.return_value = "Invalid JSON"

    with pytest.raises(ValueError):
        extractor.extract("Please submit the report.")


def test_invalid_field_type_rejected(extractor, llm_client):
    llm_client.generate.return_value = json.dumps({
        "deadlines": "Tomorrow"
    })

    with pytest.raises(ValueError):
        extractor.extract("Submit the report tomorrow.")


def test_missing_information_uses_defaults(extractor, llm_client):
    llm_client.generate.return_value = json.dumps({})

    result = extractor.extract("Hello!")

    assert result.sender is None
    assert result.recipients == []
    assert result.deadlines == []
    assert result.action_items == []


def test_markdown_json_response(
    extractor, llm_client, valid_extraction
):
    llm_client.generate.return_value = (
        "```json\n" + json.dumps(valid_extraction) + "\n```"
    )

    result = extractor.extract("Please submit the report.")

    assert result.sender == "Alex"
    assert result.deadlines == ["June 10"]


def test_llm_failure_propagated(extractor, llm_client):
    llm_client.generate.side_effect = RuntimeError(
        "Gemini unavailable"
    )

    with pytest.raises(RuntimeError):
        extractor.extract("Please submit the report.")