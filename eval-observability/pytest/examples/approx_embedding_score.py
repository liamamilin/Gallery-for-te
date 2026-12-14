"""驱动：pytest.approx 比较 embedding 相似度浮点分数。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import math
    import pytest


    def cosine(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
        return dot / (na * nb)


    def test_embedding_similarity_approx():
        # 模拟归一化向量上的微小浮点误差
        query = [0.1, 0.2, 0.3]
        doc = [0.10000001, 0.2, 0.3]
        score = cosine(query, doc)
        assert score == pytest.approx(1.0, abs=1e-5)
        assert score == pytest.approx(0.9999999, rel=1e-5)
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-approx-") as td:
        root = Path(td)
        (root / "test_approx.py").write_text(TEST_SRC, encoding="utf-8")
        print("== approx：embedding 相似度 ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "1 passed" in out
        print("摘要：浮点相似度用 approx(abs=/rel=) 断言，避免 == 直接比较失败。")
        print("PASS")


if __name__ == "__main__":
    main()
