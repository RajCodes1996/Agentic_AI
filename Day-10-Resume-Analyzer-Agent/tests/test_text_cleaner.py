
from src.utils.text_cleaner import TextCleaner


def test_clean_normal_text():

    text = "John Doe Python Developer"

    result = TextCleaner.clean(text)

    assert result == "John Doe Python Developer"


def test_clean_extra_spaces():

    text = "John     Doe     Python"

    result = TextCleaner.clean(text)

    assert result == "John Doe Python"


def test_clean_extra_blank_lines():

    text = "John Doe\n\n\n\nPython Developer"

    result = TextCleaner.clean(text)

    assert result == "John Doe\n\nPython Developer"


def test_clean_empty_text():

    assert TextCleaner.clean("") == ""


def test_clean_none():

    assert TextCleaner.clean(None) == ""


def test_clean_control_characters():

    text = "John\x00Doe\x07Python"

    result = TextCleaner.clean(text)

    assert result == "John Doe Python"


def test_clean_preserves_line_breaks():

    text = "John Doe\nPython Developer"

    result = TextCleaner.clean(text)

    assert result == "John Doe\nPython Developer"
