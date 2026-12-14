"""cwd：在指定工作目录运行工具（如数据集根目录）。"""
import subprocess
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    work = root / "fixtures" / "cwd_demo"
    work.mkdir(parents=True, exist_ok=True)
    (work / "marker.txt").write_text("here", encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-c", "from pathlib import Path; print(Path('marker.txt').read_text())"],
        cwd=str(work),
        capture_output=True,
        text=True,
        check=True,
    )
    print("读到:", proc.stdout.strip())
    assert proc.stdout.strip() == "here"
    print("PASS")


if __name__ == "__main__":
    main()
