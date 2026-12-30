import pytest

from unittest.mock import Mock

from src.tools.tool_registry import ToolRegistry


@pytest.fixture
def registry():
    instance = ToolRegistry()
    instance.register("calculator", Mock(execute=Mock(return_value=42)))
    return instance


def test_register_tool():
    registry = ToolRegistry()
    registry.register("calculator", Mock(execute=Mock()))

    assert "calculator" in registry.list_tools()


def test_duplicate_registration(registry):
    with pytest.raises(ValueError):
        registry.register("calculator", Mock(execute=Mock()))


def test_get_tool(registry):
    assert registry.get_tool("calculator") is not None


def test_unknown_tool(registry):
    with pytest.raises(ValueError):
        registry.get_tool("unknown")


def test_execute_tool(registry):
    result = registry.execute("calculator", {"expression": "10+20"})

    assert result == 42


def test_invalid_tool_input(registry):
    with pytest.raises(ValueError):
        registry.execute("calculator", "invalid")


def test_invalid_tool_registration():
    registry = ToolRegistry()

    with pytest.raises(ValueError):
        registry.register("invalid", object())


def test_empty_tool_name():
    registry = ToolRegistry()

    with pytest.raises(ValueError):
        registry.register("", Mock(execute=Mock()))