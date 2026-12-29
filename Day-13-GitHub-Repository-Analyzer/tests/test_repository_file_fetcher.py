
import base64
from unittest.mock import Mock

import pytest

from src.services.repository_fetcher import RepositoryFetcher


REPOSITORY_URL = "https://github.com/example/project"


def encoded_file(content):
    return {
        "type": "file",
        "size": len(content.encode("utf-8")),
        "encoding": "base64",
        "content": base64.b64encode(
            content.encode("utf-8")
        ).decode("utf-8")
    }


def test_fetches_and_decodes_file_content(monkeypatch):
    fetcher = RepositoryFetcher()

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: encoded_file("print('Hello World')")
    )

    result = fetcher.get_file_content(
        REPOSITORY_URL,
        "main.py"
    )

    assert result == "print('Hello World')"


def test_uses_correct_github_endpoint(monkeypatch):
    fetcher = RepositoryFetcher()
    mock_get = Mock(return_value=encoded_file("print('Hello')"))

    monkeypatch.setattr(fetcher, "_get", mock_get)

    fetcher.get_file_content(
        REPOSITORY_URL,
        "src/main.py"
    )

    mock_get.assert_called_once_with(
        "/repos/example/project/contents/src/main.py"
    )


def test_returns_none_for_large_file(monkeypatch):
    fetcher = RepositoryFetcher()

    data = encoded_file("x" * 20)
    data["size"] = 20

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: data
    )

    result = fetcher.get_file_content(
        REPOSITORY_URL,
        "large.py",
        max_size=10
    )

    assert result is None


def test_returns_none_for_binary_file(monkeypatch):
    fetcher = RepositoryFetcher()

    data = {
        "type": "file",
        "size": 100,
        "encoding": "none",
        "content": ""
    }

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: data
    )

    result = fetcher.get_file_content(
        REPOSITORY_URL,
        "image.png"
    )

    assert result is None


def test_returns_none_for_invalid_utf8(monkeypatch):
    fetcher = RepositoryFetcher()

    data = {
        "type": "file",
        "size": 2,
        "encoding": "base64",
        "content": base64.b64encode(
            b"\xff\xfe"
        ).decode("utf-8")
    }

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: data
    )

    result = fetcher.get_file_content(
        REPOSITORY_URL,
        "binary.dat"
    )

    assert result is None


def test_returns_none_for_directory(monkeypatch):
    fetcher = RepositoryFetcher()

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: {
            "type": "dir",
            "name": "src"
        }
    )

    result = fetcher.get_file_content(
        REPOSITORY_URL,
        "src"
    )

    assert result is None


@pytest.mark.parametrize(
    "file_path",
    [
        "",
        "../secret.py",
        "/absolute/path.py",
        "src/../secret.py",
        "src\\main.py"
    ]
)
def test_rejects_invalid_file_paths(file_path):
    fetcher = RepositoryFetcher()

    with pytest.raises(ValueError):
        fetcher.get_file_content(
            REPOSITORY_URL,
            file_path
        )


def test_fetches_multiple_files(monkeypatch):
    fetcher = RepositoryFetcher()

    contents = {
        "requirements.txt": encoded_file("requests\npytest"),
        "src/main.py": encoded_file("print('Hello')")
    }

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: contents[
            endpoint.split("/contents/")[1]
        ]
    )

    result = fetcher.get_file_contents(
        REPOSITORY_URL,
        ["requirements.txt", "src/main.py"]
    )

    assert result == {
        "requirements.txt": "requests\npytest",
        "src/main.py": "print('Hello')"
    }


def test_respects_maximum_file_count(monkeypatch):
    fetcher = RepositoryFetcher()

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: encoded_file("print('Hello')")
    )

    result = fetcher.get_file_contents(
        REPOSITORY_URL,
        ["a.py", "b.py", "c.py"],
        max_files=2
    )

    assert len(result) == 2


def test_skips_unsupported_files(monkeypatch):
    fetcher = RepositoryFetcher()

    def mock_get(endpoint):
        if endpoint.endswith("/image.png"):
            return {
                "type": "file",
                "size": 100,
                "encoding": "none"
            }

        return encoded_file("print('Hello')")

    monkeypatch.setattr(fetcher, "_get", mock_get)

    result = fetcher.get_file_contents(
        REPOSITORY_URL,
        ["image.png", "main.py"]
    )

    assert result == {
        "main.py": "print('Hello')"
    }


def test_rejects_invalid_file_paths_collection():
    fetcher = RepositoryFetcher()

    with pytest.raises(ValueError):
        fetcher.get_file_contents(
            REPOSITORY_URL,
            "main.py"
        )


def test_rejects_invalid_max_files():
    fetcher = RepositoryFetcher()

    with pytest.raises(ValueError):
        fetcher.get_file_contents(
            REPOSITORY_URL,
            ["main.py"],
            max_files=0
        )
