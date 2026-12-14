"""驱动：fixture 共享假 LLM 客户端；多个测试注入同一 setup。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import pytest


    class FakeLLM:
        def __init__(self):
            self.calls = []

        def complete(self, prompt: str) -> str:
            self.calls.append(prompt)
            return f"echo:{prompt}"


    @pytest.fixture
    def llm():
        return FakeLLM()


    def test_complete_once(llm):
        assert llm.complete("你好") == "echo:你好"
        assert llm.calls == ["你好"]


    def test_complete_twice(llm):
        llm.complete("a")
        llm.complete("b")
        assert llm.calls == ["a", "b"]
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-fix-share-") as td:
        root = Path(td)
        (root / "test_fixture_share.py").write_text(TEST_SRC, encoding="utf-8")
        print("== fixture 共享 FakeLLM ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "2 passed" in out
        print("摘要：两个测试各自拿到独立的 FakeLLM 实例（默认 function 作用域），无需在每个测试里手写 setup。")
        print("PASS")


if __name__ == "__main__":
    main()
