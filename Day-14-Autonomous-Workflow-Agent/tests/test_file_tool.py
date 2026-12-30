import pytest

from src.tools.file_tool import FileTool


@pytest.fixture
def tool(tmp_path):
    return FileTool(workspace=tmp_path / "workspace")


def test_write_file(tool):
    result = tool.execute({
        "operation": "write",
        "filename": "test.txt",
        "content": "Hello Agent!"
    })

    assert result["success"] is True


def test_read_file(tool):
    tool.execute({
        "operation": "write",
        "filename": "test.txt",
        "content": "Hello Agent!"
    })

    result = tool.execute({
        "operation": "read",
        "filename": "test.txt"
    })

    assert result["content"] == "Hello Agent!"


def test_nested_file_write(tool):
    tool.execute({
        "operation": "write",
        "filename": "reports/result.txt",
        "content": "Report generated"
    })

    result = tool.execute({
        "operation": "read",
        "filename": "reports/result.txt"
    })

    assert result["content"] == "Report generated"


def test_missing_file(tool):
    with pytest.raises(FileNotFoundError):
        tool.execute({
            "operation": "read",
            "filename": "missing.txt"
        })


def test_path_traversal_blocked(tool):
    with pytest.raises(ValueError):
        tool.execute({
            "operation": "read",
            "filename": "../secret.txt"
        })


def test_absolute_path_blocked(tool, tmp_path):
    with pytest.raises(ValueError):
        tool.execute({
            "operation": "read",
            "filename": str(tmp_path / "secret.txt")
        })


def test_invalid_operation(tool):
    with pytest.raises(ValueError):
        tool.execute({
            "operation": "delete",
            "filename": "test.txt"
        })


def test_invalid_content(tool):
    with pytest.raises(ValueError):
        tool.execute({
            "operation": "write",
            "filename": "test.txt",
            "content": 123
        })