"""驱动：yield fixture 在测试后关闭资源（模拟会话收尾）。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import pytest

    _log = []


    class Session:
        def __init__(self):
            self.open = True

        def close(self):
            self.open = False
            _log.append("closed")


    @pytest.fixture
    def session():
        s = Session()
        _log.append("opened")
        yield s
        s.close()


    def test_session_usable(session):
        assert session.open is True
        assert "opened" in _log
        assert "closed" not in _log  # teardown 尚未执行


    def test_teardown_happened():
        # 上一测试结束后 yield 后半段已跑
        assert _log == ["opened", "closed"]
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-yield-") as td:
        root = Path(td)
        (root / "test_yield.py").write_text(TEST_SRC, encoding="utf-8")
        print("== yield fixture：opened → 测试 → closed ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "2 passed" in out
        print("摘要：yield 前是 setup，yield 后是 teardown；第二个测试确认上一用例已执行 close。")
        print("PASS")


if __name__ == "__main__":
    main()
