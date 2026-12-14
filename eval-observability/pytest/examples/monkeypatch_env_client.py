"""驱动：monkeypatch 注入 API Key 与假客户端，避免真实外呼。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

APP_SRC = dedent(
    """\
    import os


    class RealClient:
        def chat(self, msg: str) -> str:
            key = os.environ.get("OPENAI_API_KEY")
            if not key:
                raise RuntimeError("缺少 OPENAI_API_KEY")
            raise RuntimeError("不应调用真实网络")


    def get_client():
        return RealClient()


    def answer(msg: str) -> str:
        return get_client().chat(msg)
    """
)

TEST_SRC = dedent(
    """\
    import app


    class FakeClient:
        def chat(self, msg: str) -> str:
            return f"fake:{msg}"


    def test_answer_with_patched_env_and_client(monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-not-real")
        monkeypatch.setattr(app, "get_client", lambda: FakeClient())
        assert app.answer("你好") == "fake:你好"
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-mp-") as td:
        root = Path(td)
        (root / "app.py").write_text(APP_SRC, encoding="utf-8")
        (root / "test_client.py").write_text(TEST_SRC, encoding="utf-8")
        print("== monkeypatch：环境变量 + 客户端 ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
            cwd=str(root),
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "1 passed" in out
        print("摘要：setenv 提供假 Key，setattr 替换 get_client；测试不触网、用例结束自动还原。")
        print("PASS")


if __name__ == "__main__":
    main()
