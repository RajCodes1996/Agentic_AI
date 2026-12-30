import pytest

from src.tools.calculator_tool import CalculatorTool


@pytest.fixture
def tool():
    return CalculatorTool()


def test_addition(tool):
    result = tool.execute({"expression": "10 + 20"})
    assert result["result"] == 30


def test_subtraction(tool):
    assert tool.execute({"expression": "20 - 5"})["result"] == 15


def test_multiplication(tool):
    assert tool.execute({"expression": "5 * 4"})["result"] == 20


def test_division(tool):
    assert tool.execute({"expression": "20 / 4"})["result"] == 5


def test_power(tool):
    assert tool.execute({"expression": "2 ** 3"})["result"] == 8


def test_operator_precedence(tool):
    assert tool.execute({"expression": "2 + 3 * 4"})["result"] == 14


def test_empty_expression(tool):
    with pytest.raises(ValueError):
        tool.execute({"expression": ""})


def test_division_by_zero(tool):
    with pytest.raises(ValueError):
        tool.execute({"expression": "10 / 0"})


def test_unsafe_expression(tool):
    with pytest.raises(ValueError):
        tool.execute({"expression": "__import__('os').system('dir')"})


def test_unsupported_operation(tool):
    with pytest.raises(ValueError):
        tool.execute({"expression": "10 > 5"})


def test_excessive_exponent(tool):
    with pytest.raises(ValueError):
        tool.execute({"expression": "2 ** 100"})