"""驱动：工厂 fixture 按需创建带不同 system prompt 的客户端。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import pytest


    class Client:
        def __init__(self, system: str):
            self.system = system

        def chat(self, user: str) -> str:
            return f"[{self.system}] {user}"


    @pytest.fixture
    def make_client():
        created = []

        def _factory(system: str = "default") -> Client:
            c = Client(system)
            created.append(c)
            return c

        _factory.created = created  # type: ignore[attr-defined]
        return _factory


    def test_factory_two_personas(make_client):
        translator = make_client("translator")
        summarizer = make_client("summarizer")
        assert translator.chat("hi") == "[translator] hi"
        assert summarizer.chat("doc") == "[summarizer] doc"
        assert len(make_client.created) == 2
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-factory-") as td:
        root = Path(td)
        (root / "test_factory.py").write_text(TEST_SRC, encoding="utf-8")
        print("== 工厂 fixture：按需造客户端 ==")
        # 也演示 pytest.main 入口
        import pytest as _pytest

        code = _pytest.main(["-q", str(root)])
        assert code == 0
        print("摘要：fixture 返回工厂函数，同一用例内可创建多个不同配置的客户端。")
        print("PASS")


if __name__ == "__main__":
    main()
