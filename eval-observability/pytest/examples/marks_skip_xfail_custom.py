"""驱动：skip / xfail / 自定义 mark；用 -m 过滤只跑 llm 用例。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

CONFTEST = dedent(
    """\
    import pytest


    def pytest_configure(config):
        config.addinivalue_line("markers", "llm: LLM 相关用例")
        config.addinivalue_line("markers", "slow: 慢速用例")
    """
)

TEST_SRC = dedent(
    """\
    import pytest


    @pytest.mark.llm
    def test_llm_ok():
        assert "ok" == "ok"


    @pytest.mark.skip(reason="尚未接入真实向量库")
    def test_vector_store_pending():
        assert False


    @pytest.mark.xfail(reason="已知：假客户端偶发空串", strict=False)
    def test_known_flake():
        assert ""  # 故意失败 → 报告为 xfailed


    @pytest.mark.slow
    def test_slow_not_selected_by_default_filter():
        assert True
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-marks-") as td:
        root = Path(td)
        (root / "conftest.py").write_text(CONFTEST, encoding="utf-8")
        (root / "test_marks.py").write_text(TEST_SRC, encoding="utf-8")

        print("== 全量收集（含 skip / xfail）==")
        proc_all = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out_all = (proc_all.stdout or "") + (proc_all.stderr or "")
        print(out_all.rstrip())
        assert proc_all.returncode == 0
        assert "1 passed" in out_all or "2 passed" in out_all
        assert "1 skipped" in out_all
        assert "1 xfailed" in out_all

        print("== 仅 -m llm ==")
        proc_m = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-m", "llm", str(root)],
            capture_output=True,
            text=True,
        )
        out_m = (proc_m.stdout or "") + (proc_m.stderr or "")
        print(out_m.rstrip())
        assert proc_m.returncode == 0
        assert "1 passed" in out_m
        assert "deselected" in out_m or "1 passed" in out_m

        print("摘要：skip 不计失败；xfail 失败记为预期失败；自定义 mark + -m 可只跑 LLM 子集。")
        print("PASS")


if __name__ == "__main__":
    main()
