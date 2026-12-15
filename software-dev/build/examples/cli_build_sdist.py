"""CLI：python -m build --sdist。"""
from __future__ import annotations

import subprocess
import sys
from _util import outdir_under, prepare_srcdir


def main() -> None:
    src = prepare_srcdir()
    out = outdir_under(src)
    proc = subprocess.run(
        [sys.executable, "-m", "build", "--sdist", "--outdir", str(out), str(src)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr)
        raise SystemExit(proc.returncode)
    sdists = list(out.glob("*.tar.gz"))
    print("sdist", sdists[0].name if sdists else "MISSING")
    assert sdists, "expected sdist"
    print("sdist ok")
    print("PASS")


if __name__ == "__main__":
    main()
