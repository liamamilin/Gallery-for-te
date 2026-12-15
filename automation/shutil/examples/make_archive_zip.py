#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "shutil_work"
FIX.mkdir(parents=True, exist_ok=True)

import shutil
def main():
    src = FIX / "arch_src"; src.mkdir(exist_ok=True)
    (src / "a.txt").write_text("a", encoding="utf-8")
    base = FIX / "arch_out"
    path = shutil.make_archive(str(base), "zip", root_dir=src)
    print("archive=", path)
    assert Path(path).exists()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
