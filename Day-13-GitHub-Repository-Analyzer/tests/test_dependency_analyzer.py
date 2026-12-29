
import pytest

from src.analyzers.dependency_analyzer import DependencyAnalyzer


@pytest.fixture
def analyzer():
    return DependencyAnalyzer()


@pytest.fixture
def sample_repository():

    return {
        "repository": "sample/project",
        "tree": [
            {"path": "main.py", "type": "blob"},
            {"path": "app.py", "type": "blob"},
            {"path": "script.js", "type": "blob"},
            {"path": "component.jsx", "type": "blob"},
            {"path": "index.html", "type": "blob"},
            {"path": "styles.css", "type": "blob"},
            {"path": "README.md", "type": "blob"},
            {"path": "src", "type": "tree"}
        ]
    }


def test_detects_programming_languages(
    analyzer,
    sample_repository
):

    result = analyzer.analyze(sample_repository)

    assert result["languages"]["Python"] == 2
    assert result["languages"]["JavaScript"] == 2
    assert result["languages"]["HTML"] == 1
    assert result["languages"]["CSS"] == 1


def test_identifies_primary_language(
    analyzer,
    sample_repository
):

    result = analyzer.analyze(sample_repository)

    assert result["primary_language"] == "Python"


def test_counts_detected_languages(
    analyzer,
    sample_repository
):

    result = analyzer.analyze(sample_repository)

    assert result["total_languages"] == 4


def test_ignores_unsupported_extensions(analyzer):

    result = analyzer.analyze({
        "tree": [
            {"path": "README.md", "type": "blob"},
            {"path": "image.png", "type": "blob"}
        ]
    })

    assert result["languages"] == {}
    assert result["primary_language"] is None


def test_extracts_python_dependencies(analyzer):

    file_contents = {
        "requirements.txt": """
        requests==2.31.0
        streamlit>=1.30.0
        pytest
        # comment
        """
    }

    result = analyzer.analyze(
        {"tree": []},
        file_contents
    )

    assert result["dependencies"] == [
        "pytest",
        "requests",
        "streamlit"
    ]

    assert result["total_dependencies"] == 3


def test_extracts_javascript_dependencies(analyzer):

    file_contents = {
        "package.json": """
        {
            "dependencies": {
                "react": "^18.0.0",
                "axios": "^1.0.0"
            },
            "devDependencies": {
                "vite": "^5.0.0"
            }
        }
        """
    }

    result = analyzer.analyze(
        {"tree": []},
        file_contents
    )

    assert result["dependencies"] == [
        "axios",
        "react",
        "vite"
    ]


def test_extracts_dependencies_from_multiple_files(analyzer):

    file_contents = {
        "requirements.txt": "requests\npytest",
        "frontend/package.json": """
        {
            "dependencies": {
                "react": "^18.0.0"
            }
        }
        """
    }

    result = analyzer.analyze(
        {"tree": []},
        file_contents
    )

    assert result["total_dependencies"] == 3
    assert "requests" in result["dependencies"]
    assert "pytest" in result["dependencies"]
    assert "react" in result["dependencies"]


def test_handles_empty_repository(analyzer):

    result = analyzer.analyze({
        "tree": []
    })

    assert result["languages"] == {}
    assert result["primary_language"] is None
    assert result["total_dependencies"] == 0


def test_rejects_invalid_repository_data(analyzer):

    with pytest.raises(ValueError):
        analyzer.analyze(None)


def test_rejects_invalid_file_contents(analyzer):

    with pytest.raises(ValueError):
        analyzer.analyze(
            {"tree": []},
            file_contents="invalid"
        )


def test_rejects_invalid_package_json(analyzer):

    with pytest.raises(ValueError):
        analyzer.analyze(
            {"tree": []},
            file_contents={
                "package.json": "{invalid json}"
            }
        )
