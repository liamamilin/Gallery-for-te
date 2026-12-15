"""检查 dist 产物命名。"""
from __future__ import annotations

import subprocess
import sys

from _util import outdir_under, prepare_srcdir


def main() -> None:
    src = prepare_srcdir()
    out = outdir_under(src)
    proc = subprocess.run(
        [sys.executable, "-m", "build", "--outdir", str(out), str(src)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr)
        raise SystemExit(proc.returncode)
    names = [p.name for p in out.iterdir()]
    print("files", names)
    assert any("0.1.0" in n and n.endswith(".tar.gz") for n in names)
    assert any("0.1.0" in n and n.endswith(".whl") for n in names)
    assert any("tiny" in n.lower() for n in names)
    print("artifacts ok")
    print("PASS")


if __name__ == "__main__":
    main()
