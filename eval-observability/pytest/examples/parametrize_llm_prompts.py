"""驱动：parametrize 用同一断言测多组 LLM prompt / 期望片段。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import pytest


    def fake_complete(prompt: str) -> str:
        # 极简「模型」：关键词路由
        if "翻译" in prompt:
            return "Hello"
        if "摘要" in prompt:
            return "要点：测试驱动"
        if "分类" in prompt:
            return "标签: tech"
        return "unknown"


    @pytest.mark.parametrize(
        "prompt,needle",
        [
            ("请翻译：你好", "Hello"),
            ("请摘要：pytest 很有用", "要点"),
            ("请分类：LLM 评测", "tech"),
        ],
    )
    def test_prompt_contains(prompt, needle):
        out = fake_complete(prompt)
        assert needle in out
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-param-") as td:
        root = Path(td)
        (root / "test_prompts.py").write_text(TEST_SRC, encoding="utf-8")
        print("== parametrize：3 组 prompt ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "3 passed" in out
        print("摘要：一组测试函数展开为 3 条用例，适合评测多 prompt 回归。")
        print("PASS")


if __name__ == "__main__":
    main()
