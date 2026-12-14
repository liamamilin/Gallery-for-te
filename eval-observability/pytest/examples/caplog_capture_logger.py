"""驱动：caplog 捕获应用 logger，断言 LLM 调用日志文案。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import logging


    log = logging.getLogger("llm.app")


    def call_model(prompt: str) -> str:
        log.info("请求模型 prompt_len=%s", len(prompt))
        log.warning("使用假客户端，非生产")
        return "ok"


    def test_logs_request(caplog):
        with caplog.at_level(logging.INFO, logger="llm.app"):
            assert call_model("hello world") == "ok"
        assert "请求模型 prompt_len=11" in caplog.text
        assert any(r.levelname == "WARNING" for r in caplog.records)
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-caplog-") as td:
        root = Path(td)
        (root / "test_caplog.py").write_text(TEST_SRC, encoding="utf-8")
        print("== caplog 捕获 logger ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "1 passed" in out
        print("摘要：caplog.at_level + caplog.text/records 可断言应用侧可观测日志，无需看 stderr。")
        print("PASS")


if __name__ == "__main__":
    main()
