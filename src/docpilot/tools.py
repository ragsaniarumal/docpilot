from __future__ import annotations

import ast
import operator
import re

NUMBER_RE = re.compile(r"[-+]?\$?\s*([0-9][0-9,]*(?:\.[0-9]+)?)")


def parse_number(value: str):
    m = NUMBER_RE.search(str(value))
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", ""))
    except ValueError:
        return None


_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def safe_calculate(expression: str):
    node = ast.parse(expression, mode="eval").body

    def visit(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return float(n.value)
        if isinstance(n, ast.BinOp) and type(n.op) in _ALLOWED_BINOPS:
            return _ALLOWED_BINOPS[type(n.op)](visit(n.left), visit(n.right))
        raise ValueError("unsupported arithmetic expression")

    return float(visit(node))


def format_number(value: float):
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.2f}".rstrip("0").rstrip(".")
