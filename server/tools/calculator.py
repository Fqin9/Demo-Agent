import ast
import math
import operator
from typing import Any

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
FUNCS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "sqrt": math.sqrt,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "abs": abs,
    "ceil": math.ceil,
    "floor": math.floor,
}
CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}
MAX_ABS_VALUE = 10**100
MAX_POWER_EXPONENT = 100


def _ensure_safe_number(value: Any) -> Any:
    if isinstance(value, (int, float)) and abs(value) > MAX_ABS_VALUE:
        raise ValueError("calculation result is too large")
    return value


def _eval_node(node: ast.AST) -> Any:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool):
            raise ValueError("Boolean constants are not supported")
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants are supported")

    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise ValueError(f"Unknown constant: {node.id}")

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in OPS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if op_type is ast.Pow and abs(right) > MAX_POWER_EXPONENT:
            raise ValueError("power exponent is too large")
        return _ensure_safe_number(OPS[op_type](left, right))

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in OPS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        return _ensure_safe_number(OPS[op_type](_eval_node(node.operand)))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("Only simple function calls are supported")

        func_name = node.func.id
        if func_name not in FUNCS:
            raise ValueError(f"Unknown function: {func_name}")

        args = [_eval_node(arg) for arg in node.args]
        if node.keywords:
            raise ValueError("Keyword arguments are not supported")

        return _ensure_safe_number(FUNCS[func_name](*args))

    raise ValueError(f"Unsupported expression: {type(node).__name__}")


def calculate(expression: str) -> str:
    if not isinstance(expression, str) or not expression.strip():
        return "Error: expression must be a non-empty string"

    if len(expression) > 500:
        return "Error: expression is too long"

    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree)
        return str(result)
    except ZeroDivisionError:
        return "Error: division by zero"
    except Exception as exc:
        return f"Error: {exc}"
