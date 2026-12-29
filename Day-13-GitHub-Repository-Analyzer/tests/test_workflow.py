
from unittest.mock import Mock

import pytest

from src.graph.workflow import RepositoryAnalysisWorkflow


REPOSITORY_URL = "https://github.com/example/project"


@pytest.fixture
def workflow():
    fetcher = Mock()
    structure_analyzer = Mock()
    dependency_analyzer = Mock()
    code_agent = Mock()

    fetcher.get_repository_info.return_value = {
        "name": "project",
        "full_name": "example/project",
        "language": "Python",
        "stars": 10
    }

    fetcher.get_repository_tree.return_value = {
        "repository": "example/project",
        "tree": [
            {"path": "app.py", "type": "blob"},
            {"path": "utils.py", "type": "blob"},
            {"path": "requirements.txt", "type": "blob"},
            {"path": "README.md", "type": "blob"},
            {"path": "src", "type": "tree"}
        ],
        "truncated": False
    }

    structure_analyzer.analyze.return_value = {
        "total_files": 4,
        "total_directories": 1
    }

    fetcher.get_file_contents.return_value = {
        "app.py": "print('Hello')",
        "utils.py": "def add(a, b): return a + b",
        "requirements.txt": "requests"
    }

    dependency_analyzer.analyze.return_value = {
        "languages": {"Python": 2},
        "primary_language": "Python",
        "dependencies": ["requests"]
    }

    code_agent.analyze.return_value = {
        "analysis": "Python project analysis.",
        "files_analyzed": ["app.py", "utils.py"],
        "total_files_analyzed": 2,
        "characters_analyzed": 45
    }

    instance = RepositoryAnalysisWorkflow(
        repository_fetcher=fetcher,
        structure_analyzer=structure_analyzer,
        dependency_analyzer=dependency_analyzer,
        code_analysis_agent=code_agent
    )

    return instance, fetcher, structure_analyzer, dependency_analyzer, code_agent


def test_workflow_returns_final_report(workflow):
    instance, *_ = workflow

    result = instance.run(REPOSITORY_URL)

    assert "final_report" in result
    assert "repository" in result["final_report"]
    assert "structure" in result["final_report"]
    assert "dependencies" in result["final_report"]
    assert "code_analysis" in result["final_report"]


def test_fetches_repository_information(workflow):
    instance, fetcher, *_ = workflow

    instance.run(REPOSITORY_URL)

    fetcher.get_repository_info.assert_called_once_with(
        REPOSITORY_URL
    )

    fetcher.get_repository_tree.assert_called_once_with(
        REPOSITORY_URL
    )


def test_runs_structure_analysis(workflow):
    instance, _, analyzer, *_ = workflow

    instance.run(REPOSITORY_URL)

    analyzer.analyze.assert_called_once()


def test_fetches_selected_repository_files(workflow):
    instance, fetcher, *_ = workflow

    instance.run(REPOSITORY_URL)

    fetcher.get_file_contents.assert_called_once()

    kwargs = fetcher.get_file_contents.call_args.kwargs

    assert kwargs["repository_url"] == REPOSITORY_URL
    assert "app.py" in kwargs["file_paths"]
    assert "requirements.txt" in kwargs["file_paths"]


def test_runs_dependency_analysis(workflow):
    instance, _, _, analyzer, _ = workflow

    instance.run(REPOSITORY_URL)

    analyzer.analyze.assert_called_once()


def test_runs_ai_code_analysis(workflow):
    instance, _, _, _, code_agent = workflow

    instance.run(REPOSITORY_URL)

    code_agent.analyze.assert_called_once_with({
        "app.py": "print('Hello')",
        "utils.py": "def add(a, b): return a + b"
    })


def test_builds_report_with_all_results(workflow):
    instance, *_ = workflow

    result = instance.run(REPOSITORY_URL)
    report = result["final_report"]

    assert report["repository"]["name"] == "project"
    assert report["structure"]["total_files"] == 4
    assert report["dependencies"]["primary_language"] == "Python"
    assert report["code_analysis"]["total_files_analyzed"] == 2


def test_rejects_empty_repository_url(workflow):
    instance, *_ = workflow

    with pytest.raises(ValueError):
        instance.run("")


def test_handles_no_supported_source_files(workflow):
    instance, fetcher, _, _, code_agent = workflow

    fetcher.get_repository_tree.return_value = {
        "repository": "example/project",
        "tree": [
            {"path": "README.md", "type": "blob"},
            {"path": "image.png", "type": "blob"}
        ],
        "truncated": False
    }

    fetcher.get_file_contents.return_value = {
        "README.md": "# Example project"
    }

    result = instance.run(REPOSITORY_URL)

    assert result["final_report"]["code_analysis"]["total_files_analyzed"] == 0
    code_agent.analyze.assert_not_called()
