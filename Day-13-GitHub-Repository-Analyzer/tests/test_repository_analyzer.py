
import pytest

from src.analyzers.repository_analyzer import (
    RepositoryStructureAnalyzer
)


@pytest.fixture
def analyzer():
    return RepositoryStructureAnalyzer()


@pytest.fixture
def sample_repository():

    return {
        "repository": "openai/sample-project",
        "truncated": False,
        "tree": [
            {"path": "README.md", "type": "blob"},
            {"path": "requirements.txt", "type": "blob"},
            {"path": "main.py", "type": "blob"},
            {"path": "app.py", "type": "blob"},
            {"path": "src", "type": "tree"},
            {"path": "tests", "type": "tree"},
            {"path": "src/agent.py", "type": "blob"},
            {"path": "tests/test_agent.py", "type": "blob"},
            {"path": "config.json", "type": "blob"}
        ]
    }


def test_analyzer_counts_files(analyzer, sample_repository):

    result = analyzer.analyze(sample_repository)

    assert result["total_files"] == 7


def test_analyzer_counts_directories(analyzer, sample_repository):

    result = analyzer.analyze(sample_repository)

    assert result["total_directories"] == 2


def test_analyzer_detects_file_extensions(
    analyzer,
    sample_repository
):

    result = analyzer.analyze(sample_repository)

    assert result["file_extensions"][".py"] == 4
    assert result["file_extensions"][".md"] == 1
    assert result["file_extensions"][".txt"] == 1
    assert result["file_extensions"][".json"] == 1


def test_analyzer_identifies_important_files(
    analyzer,
    sample_repository
):

    result = analyzer.analyze(sample_repository)

    assert "README.md" in result["important_files"]
    assert "requirements.txt" in result["important_files"]


def test_analyzer_identifies_top_level_items(
    analyzer,
    sample_repository
):

    result = analyzer.analyze(sample_repository)

    names = [
        item["name"]
        for item in result["top_level_items"]
    ]

    assert "README.md" in names
    assert "src" in names
    assert "tests" in names
    assert "agent.py" not in names


def test_analyzer_returns_repository_name(
    analyzer,
    sample_repository
):

    result = analyzer.analyze(sample_repository)

    assert result["repository"] == "openai/sample-project"


def test_analyzer_handles_empty_repository(analyzer):

    result = analyzer.analyze({
        "repository": "openai/empty",
        "tree": [],
        "truncated": False
    })

    assert result["total_files"] == 0
    assert result["total_directories"] == 0
    assert result["file_extensions"] == {}
    assert result["important_files"] == []
    assert result["top_level_items"] == []


def test_analyzer_rejects_invalid_repository_data(analyzer):

    with pytest.raises(ValueError):
        analyzer.analyze(None)


def test_analyzer_rejects_invalid_tree(analyzer):

    with pytest.raises(ValueError):
        analyzer.analyze({
            "repository": "openai/sample",
            "tree": None
        })


def test_analyzer_preserves_truncated_status(analyzer):

    result = analyzer.analyze({
        "repository": "openai/large-project",
        "tree": [],
        "truncated": True
    })

    assert result["truncated"] is True
