"""读取 wheel 内 METADATA。"""
from __future__ import annotations

import subprocess
import sys
import zipfile
from email.parser import Parser

from _util import outdir_under, prepare_srcdir


def main() -> None:
    src = prepare_srcdir()
    out = outdir_under(src)
    proc = subprocess.run(
        [sys.executable, "-m", "build", "--wheel", "--outdir", str(out), str(src)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr)
        raise SystemExit(proc.returncode)
    whl = next(out.glob("*.whl"))
    with zipfile.ZipFile(whl) as zf:
        meta_name = next(n for n in zf.namelist() if n.endswith(".dist-info/METADATA"))
        raw = zf.read(meta_name).decode("utf-8")
    msg = Parser().parsestr(raw)
    print("Name", msg.get("Name"))
    print("Version", msg.get("Version"))
    assert msg.get("Name", "").replace("_", "-").lower() in {"tiny-pkg", "tiny_pkg"}
    assert msg.get("Version") == "0.1.0"
    print("meta ok")
    print("PASS")


if __name__ == "__main__":
    main()
