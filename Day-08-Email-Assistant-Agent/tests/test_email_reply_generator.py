import json
import pytest
from unittest.mock import Mock

from src.services.email_reply_generator import EmailReplyGenerator
from src.schemas.email_schemas import EmailReplyOutput


@pytest.fixture
def llm_client():
    return Mock()


@pytest.fixture
def generator(llm_client):
    return EmailReplyGenerator(llm_client)


@pytest.fixture
def valid_reply():
    return {
        "subject": "Re: Project Update",
        "greeting": "Hi Alex,",
        "body": "Thank you for sharing the update.",
        "closing": "Best regards,",
        "tone": "professional"
    }


def test_successful_reply(generator, llm_client, valid_reply):
    llm_client.generate.return_value = json.dumps(valid_reply)

    result = generator.generate("Please review the project update.")

    assert isinstance(result, EmailReplyOutput)
    assert result.subject == "Re: Project Update"
    assert result.body == valid_reply["body"]
    assert result.tone == "professional"


def test_empty_email_rejected(generator):
    with pytest.raises(ValueError):
        generator.generate("")


def test_whitespace_email_rejected(generator):
    with pytest.raises(ValueError):
        generator.generate("   ")


def test_invalid_json_rejected(generator, llm_client):
    llm_client.generate.return_value = "Invalid JSON"

    with pytest.raises(ValueError):
        generator.generate("Please review the invoice.")


def test_missing_required_fields_rejected(generator, llm_client):
    llm_client.generate.return_value = json.dumps({
        "subject": "Re: Invoice"
    })

    with pytest.raises(ValueError):
        generator.generate("Please review the invoice.")


def test_markdown_json_response(generator, llm_client, valid_reply):
    llm_client.generate.return_value = (
        "```json\n" + json.dumps(valid_reply) + "\n```"
    )

    result = generator.generate("Please review the project update.")

    assert result.subject == valid_reply["subject"]


def test_custom_reply_instructions(generator, llm_client, valid_reply):
    llm_client.generate.return_value = json.dumps(valid_reply)

    generator.generate(
        "Please review the project update.",
        instructions="Keep the reply short and friendly."
    )

    prompt = llm_client.generate.call_args.args[0]
    assert "Keep the reply short and friendly." in prompt


def test_llm_failure_propagated(generator, llm_client):
    llm_client.generate.side_effect = RuntimeError(
        "Gemini unavailable"
    )

    with pytest.raises(RuntimeError):
        generator.generate("Please review this email.")