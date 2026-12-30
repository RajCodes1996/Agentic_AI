import ast
import operator


class CalculatorTool:
    """Safely evaluates basic mathematical expressions."""

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def execute(self, input_data):
        expression = input_data.get("expression")

        if not isinstance(expression, str) or not expression.strip():
            raise ValueError("A valid mathematical expression is required.")

        try:
            tree = ast.parse(expression, mode="eval")
            result = self._evaluate(tree.body)

            if isinstance(result, bool) or not isinstance(result, (int, float)):
                raise ValueError("Expression must produce a number.")

            if abs(result) > 1e100:
                raise ValueError("Result exceeds the permitted limit.")

            return {
                "success": True,
                "result": result,
                "expression": expression,
            }

        except (SyntaxError, ZeroDivisionError, OverflowError) as exc:
            raise ValueError(
                f"Invalid mathematical expression: {exc}"
            ) from exc

    def _evaluate(self, node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(
                node.value, (int, float)
            ):
                raise ValueError("Only numeric values are allowed.")

            return node.value

        if isinstance(node, ast.BinOp):
            operation = self.OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported mathematical operator.")

            left = self._evaluate(node.left)
            right = self._evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent exceeds the permitted limit.")

            result = operation(left, right)

            if isinstance(result, complex):
                raise ValueError("Complex results are not supported.")

            return result

        if isinstance(node, ast.UnaryOp):
            operation = self.OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported unary operator.")

            return operation(self._evaluate(node.operand))

        raise ValueError("Expression contains an unsupported operation.")