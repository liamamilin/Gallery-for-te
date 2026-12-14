"""驱动：在临时目录写第一个断言测试，用 pytest 收集并跑通。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    def add(a: int, b: int) -> int:
        return a + b


    def test_add_positive():
        assert add(2, 3) == 5


    def test_add_zero():
        assert add(0, 7) == 7
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-basic-") as td:
        root = Path(td)
        (root / "test_add.py").write_text(TEST_SRC, encoding="utf-8")
        print("== 临时测试目录 ==")
        print(root)
        print("== 运行：python -m pytest -q ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0, f"期望退出码 0，实际 {proc.returncode}"
        assert "2 passed" in out, "期望摘要含 2 passed"
        print("摘要：收集到 2 个测试，全部通过；这是最小可运行的 pytest 闭环。")
        print("PASS")


if __name__ == "__main__":
    main()
