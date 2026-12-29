
import pytest
import requests

from src.services.repository_fetcher import RepositoryFetcher

@pytest.fixture
def fetcher():
    return RepositoryFetcher()

def test_parse_repository_url(fetcher):

    owner, repository = fetcher.parse_repository_url(
        "https://github.com/openai/gym"
    )

    assert owner == "openai"
    assert repository == "gym"

def test_parse_repository_url_with_git_suffix(fetcher):

    owner, repository = fetcher.parse_repository_url(
        "https://github.com/openai/gym.git"
    )

    assert owner == "openai"
    assert repository == "gym"

@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        None,
        "https://gitlab.com/user/project",
        "https://github.com/",
        "https://github.com/user/repo/issues",
        "not-a-url"
    ]
)
def test_rejects_invalid_repository_urls(fetcher, url):

    with pytest.raises(ValueError):
        fetcher.parse_repository_url(url)

def test_get_repository_info(fetcher, monkeypatch):

    mock_data = {
        "name": "gym",
        "full_name": "openai/gym",
        "description": "A toolkit for reinforcement learning.",
        "html_url": "https://github.com/openai/gym",
        "language": "Python",
        "stargazers_count": 100,
        "forks_count": 20,
        "open_issues_count": 5,
        "default_branch": "main",
        "created_at": "2020-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z"
    }

    monkeypatch.setattr(
        fetcher,
        "_get",
        lambda endpoint: mock_data
    )

    result = fetcher.get_repository_info(
        "https://github.com/openai/gym"
    )

    assert result["name"] == "gym"
    assert result["full_name"] == "openai/gym"
    assert result["language"] == "Python"
    assert result["stars"] == 100
    assert result["default_branch"] == "main"

def test_get_repository_tree(fetcher, monkeypatch):

    repository_info = {
        "full_name": "openai/gym",
        "default_branch": "main"
    }

    tree_data = {
        "tree": [
            {
                "path": "README.md",
                "type": "blob"
            },
            {
                "path": "src",
                "type": "tree"
            }
        ],
        "truncated": False
    }

    def mock_get(endpoint):

        if endpoint == "/repos/openai/gym":
            return repository_info

        return tree_data

    monkeypatch.setattr(
        fetcher,
        "_get",
        mock_get
    )

    result = fetcher.get_repository_tree(
        "https://github.com/openai/gym"
    )

    assert result["repository"] == "openai/gym"
    assert len(result["tree"]) == 2
    assert result["truncated"] is False


def test_github_request_failure(fetcher, monkeypatch):

    def mock_get(endpoint, **kwargs):
        raise requests.RequestException("Connection failed")

    monkeypatch.setattr(
        fetcher.session,
        "get",
        mock_get
    )

    with pytest.raises(RuntimeError):
        fetcher._get("/repos/openai/gym")