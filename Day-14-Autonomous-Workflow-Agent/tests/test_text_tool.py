import pytest

from src.tools.text_tool import TextTool


@pytest.fixture
def tool():
    return TextTool()


def test_uppercase(tool):
    assert tool.execute({
        "text": "hello",
        "operation": "uppercase"
    })["result"] == "HELLO"


def test_lowercase(tool):
    assert tool.execute({
        "text": "HELLO",
        "operation": "lowercase"
    })["result"] == "hello"


def test_title(tool):
    assert tool.execute({
        "text": "hello world",
        "operation": "title"
    })["result"] == "Hello World"


def test_reverse(tool):
    assert tool.execute({
        "text": "hello",
        "operation": "reverse"
    })["result"] == "olleh"


def test_word_count(tool):
    assert tool.execute({
        "text": "Hello beautiful world",
        "operation": "word_count"
    })["result"] == 3


def test_character_count(tool):
    assert tool.execute({
        "text": "Hello",
        "operation": "character_count"
    })["result"] == 5


def test_strip(tool):
    assert tool.execute({
        "text": "  hello  ",
        "operation": "strip"
    })["result"] == "hello"


def test_invalid_operation(tool):
    with pytest.raises(ValueError):
        tool.execute({
            "text": "hello",
            "operation": "delete"
        })


def test_invalid_text(tool):
    with pytest.raises(ValueError):
        tool.execute({
            "text": 123,
            "operation": "uppercase"
        })