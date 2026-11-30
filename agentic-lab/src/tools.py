import ast
import operator

import httpx


def calculator(expression: str) -> str:
    """Evaluasi ekspresi aritmetika dengan aman (tanpa eval)."""
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}

    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return ops[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in ops:
            return ops[type(n.op)](ev(n.operand))
        raise ValueError("ekspresi tidak didukung")

    return str(ev(ast.parse(expression, mode="eval").body))


def fetch_url(url: str) -> str:
    r = httpx.get(url, timeout=15, follow_redirects=True)
    r.raise_for_status()
    return r.text[:4000]


TOOL_FUNCS = {"calculator": calculator, "fetch_url": fetch_url}

TOOLS = [
    {"name": "calculator",
     "description": "Menghitung ekspresi matematika, contoh: '(12+8)*3'. Gunakan untuk SEMUA hitungan.",
     "input_schema": {"type": "object", "properties": {"expression": {"type": "string"}},
                      "required": ["expression"]}},
    {"name": "fetch_url",
     "description": "Mengambil isi teks dari sebuah URL publik.",
     "input_schema": {"type": "object", "properties": {"url": {"type": "string"}},
                      "required": ["url"]}},
]
