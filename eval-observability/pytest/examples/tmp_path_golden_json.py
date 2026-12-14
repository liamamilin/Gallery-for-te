"""驱动：tmp_path 写出/读回黄金 JSON（模拟评测产物比对）。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

TEST_SRC = dedent(
    """\
    import json
    from pathlib import Path


    def dump_eval(path: Path, rows: list[dict]) -> None:
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")


    def test_golden_roundtrip(tmp_path):
        golden = tmp_path / "eval_golden.json"
        payload = [
            {"id": "p1", "score": 0.91, "label": "pass"},
            {"id": "p2", "score": 0.42, "label": "fail"},
        ]
        dump_eval(golden, payload)
        loaded = json.loads(golden.read_text(encoding="utf-8"))
        assert loaded == payload
        assert golden.exists()
        # tmp_path 在用例结束后由 pytest 清理，驱动侧不必手动删
    """
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="pytest-gallery-tmp-") as td:
        root = Path(td)
        (root / "test_golden.py").write_text(TEST_SRC, encoding="utf-8")
        print("== tmp_path 黄金 JSON ==")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(root)],
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        print(out.rstrip())
        assert proc.returncode == 0
        assert "1 passed" in out
        print("摘要：用例内用 tmp_path 写黄金文件并 roundtrip；隔离、可复现、无污染仓库。")
        print("PASS")


if __name__ == "__main__":
    main()
