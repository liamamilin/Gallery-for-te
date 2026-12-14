"""临时 chdir（兼容 3.10）。"""
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def chdir(path: Path):
    prev = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(prev)

def main() -> None:
    home = Path.cwd()
    with tempfile.TemporaryDirectory() as td:
        target = Path(td)
        with chdir(target):
            Path("mark.txt").write_text("x", encoding="utf-8")
            assert Path.cwd() == target.resolve()
        assert Path.cwd() == home
        assert (target / "mark.txt").read_text(encoding="utf-8") == "x"
    print("restored=True")
    print("PASS")

if __name__ == "__main__":
    main()

