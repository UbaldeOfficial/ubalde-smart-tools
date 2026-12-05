"""Pure calculator logic for Ubalde Smart Tools."""

import ast
import operator
import re


class Calculator:
    """Safely evaluate basic arithmetic expressions without using eval."""

    _binary_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
    }
    _unary_operators = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def evaluate(self, expression: str) -> str:
        """Evaluate an expression and return a display-ready result."""
        if not expression or not expression.strip():
            return ""

        expression = expression.replace("×", "*").replace("÷", "/").strip()
        expression = re.sub(
            r"(?<![\w.])(\d+(?:\.\d+)?)%",
            r"(\1/100)",
            expression,
        )

        try:
            tree = ast.parse(expression, mode="eval")
            value = self._evaluate_node(tree.body)
            if isinstance(value, float) and value.is_integer():
                return str(int(value))
            if isinstance(value, float):
                return format(value, ".12g")
            return str(value)
        except ZeroDivisionError:
            return "Error"
        except (SyntaxError, TypeError, ValueError, ArithmeticError):
            return "Error"

    def _evaluate_node(self, node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                return node.value
            raise ValueError("Invalid number")
        if isinstance(node, ast.BinOp):
            operation = self._binary_operators.get(type(node.op))
            if operation is None:
                raise ValueError("Unsupported operation")
            return operation(
                self._evaluate_node(node.left),
                self._evaluate_node(node.right),
            )
        if isinstance(node, ast.UnaryOp):
            operation = self._unary_operators.get(type(node.op))
            if operation is None:
                raise ValueError("Unsupported operation")
            return operation(self._evaluate_node(node.operand))
        raise ValueError("Unsupported expression")
