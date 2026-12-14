"""驱动：parametrize 的 ids= 让失败报告显示可读用例名。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import pytest


    CASES = [
        ("zh-hello", "你好", True),
        ("en-hello", "hello", True),
        ("empty", "", False),
    ]


    @pytest.mark.parametrize(
        "text,ok",
        [(t, o) for _, t, o in CASES],
        ids=[i for i, _, _ in CASES],
    )
    def test_nonempty_prompt(text, ok):
        assert (len(text) > 0) is ok
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-ids-") as td:
        root = Path(td)
        (root / "test_ids.py").write_text(TEST_SRC, encoding="utf-8")
        print("== parametrize ids（verbose 收集）==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-v", "--collect-only", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "zh-hello" in out and "en-hello" in out and "empty" in out

        print("== 实跑 ==")
        proc2 = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out2 = (proc2.stdout or "") + (proc2.stderr or "")
        print(out2.rstrip())
        assert proc2.returncode == 0
        assert "3 passed" in out2
        print("摘要：ids 出现在收集/失败节点名中，评测表用业务名比 [0]/[1] 更好读。")
        print("PASS")


if __name__ == "__main__":
    main()
