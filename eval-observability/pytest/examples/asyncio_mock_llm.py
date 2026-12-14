"""驱动：pytest-asyncio 测 async mock LLM 客户端（无外网）。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

INI = dedent(
    """\
    [pytest]
    asyncio_mode = auto
    asyncio_default_fixture_loop_scope = function
    """
)

TEST_SRC = dedent(
    """\
    import pytest


    class AsyncFakeLLM:
        async def acomplete(self, prompt: str) -> str:
            return f"async:{prompt}"


    @pytest.mark.asyncio
    async def test_async_complete():
        llm = AsyncFakeLLM()
        result = await llm.acomplete("评测题")
        assert result == "async:评测题"


    @pytest.mark.asyncio
    async def test_async_batch():
        llm = AsyncFakeLLM()
        outs = [await llm.acomplete(p) for p in ("a", "b")]
        assert outs == ["async:a", "async:b"]
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-asyncio-") as td:
        root = Path(td)
        (root / "pytest.ini").write_text(INI, encoding="utf-8")
        (root / "test_async_llm.py").write_text(TEST_SRC, encoding="utf-8")
        print("== pytest-asyncio + mock LLM ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0, out
        assert "2 passed" in out
        print("摘要：asyncio_mode=auto + async def 测试；FakeLLM 无外网，贴近 Agent 异步调用形态。")
        print("PASS")


if __name__ == "__main__":
    main()
