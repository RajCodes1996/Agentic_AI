
import pytest
from unittest.mock import Mock

from src.agents.code_analysis_agent import CodeAnalysisAgent


def test_analyzes_source_files():
    llm = Mock()
    llm.generate.return_value = "This repository contains a Python application."

    agent = CodeAnalysisAgent(llm_client=llm)

    result = agent.analyze({
        "main.py": "print('Hello World')",
        "utils.py": "def add(a, b): return a + b"
    })

    assert "Python application" in result["analysis"]
    assert result["total_files_analyzed"] == 2
    assert result["files_analyzed"] == ["main.py", "utils.py"]


def test_sends_code_to_llm():
    llm = Mock()
    llm.generate.return_value = "Code analysis completed."

    agent = CodeAnalysisAgent(llm_client=llm)

    agent.analyze({
        "main.py": "def main(): pass"
    })

    llm.generate.assert_called_once()

    prompt = llm.generate.call_args.kwargs["prompt"]

    assert "main.py" in prompt
    assert "def main(): pass" in prompt


def test_rejects_invalid_file_contents():
    agent = CodeAnalysisAgent(llm_client=Mock())

    with pytest.raises(ValueError):
        agent.analyze("not a dictionary")


def test_rejects_empty_file_contents():
    agent = CodeAnalysisAgent(llm_client=Mock())

    with pytest.raises(ValueError):
        agent.analyze({})


def test_rejects_files_without_valid_source():
    agent = CodeAnalysisAgent(llm_client=Mock())

    with pytest.raises(ValueError):
        agent.analyze({
            "main.py": "",
            "utils.py": None,
            123: "invalid path"
        })


def test_limits_number_of_files():
    llm = Mock()
    llm.generate.return_value = "Analysis completed."

    agent = CodeAnalysisAgent(llm_client=llm)

    files = {
        f"file_{i}.py": f"# File {i}"
        for i in range(8)
    }

    result = agent.analyze(files)

    assert result["total_files_analyzed"] == 5


def test_limits_total_characters():
    llm = Mock()
    llm.generate.return_value = "Analysis completed."

    agent = CodeAnalysisAgent(llm_client=llm)

    result = agent.analyze({
        "large.py": "x" * 15000
    })

    assert result["characters_analyzed"] == 12000


def test_returns_analyzed_file_names():
    llm = Mock()
    llm.generate.return_value = "Analysis completed."

    agent = CodeAnalysisAgent(llm_client=llm)

    result = agent.analyze({
        "app.py": "print('App')",
        "helper.py": "def helper(): pass"
    })

    assert result["files_analyzed"] == [
        "app.py",
        "helper.py"
    ]
