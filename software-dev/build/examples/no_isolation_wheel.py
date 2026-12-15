"""--no-isolation：当前环境构建 wheel。"""
from __future__ import annotations

import subprocess
import sys

from _util import outdir_under, prepare_srcdir


def main() -> None:
    src = prepare_srcdir()
    out = outdir_under(src)
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "build",
            "--wheel",
            "--no-isolation",
            "--outdir",
            str(out),
            str(src),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr)
        raise SystemExit(proc.returncode)
    assert list(out.glob("*.whl"))
    print("no-isolation ok")
    print("PASS")


if __name__ == "__main__":
    main()
