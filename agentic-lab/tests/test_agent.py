import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from agent import run_agent  # noqa: E402
from tools import calculator  # noqa: E402


class FakeClient:
    """LLM palsu: panggilan 1 minta tool, panggilan 2 jawab final."""
    def __init__(self, script):
        self.script, self.messages = list(script), self
    def create(self, **kw):
        return self.script.pop(0)


def tool_use(name, args, id="t1"):
    return NS(stop_reason="tool_use", content=[NS(type="tool_use", id=id, name=name, input=args)])

def final(text):
    return NS(stop_reason="end_turn", content=[NS(type="text", text=text)])


def test_calculator():
    assert calculator("(1234*56)+789") == "69893"

def test_calculator_rejects_code():
    with pytest.raises(ValueError):
        calculator("__import__('os').system('ls')")

def test_agent_uses_tool_then_answers():
    c = FakeClient([tool_use("calculator", {"expression": "2+2"}), final("Hasilnya 4")])
    assert run_agent(c, "2+2?", verbose=False) == "Hasilnya 4"

def test_agent_survives_tool_error():
    c = FakeClient([tool_use("calculator", {"expression": "abc"}), final("Maaf, gagal")])
    assert run_agent(c, "x", verbose=False) == "Maaf, gagal"

def test_agent_max_steps():
    c = FakeClient([tool_use("calculator", {"expression": "1+1"}) for _ in range(3)])
    assert "Batas langkah" in run_agent(c, "x", max_steps=3, verbose=False)
