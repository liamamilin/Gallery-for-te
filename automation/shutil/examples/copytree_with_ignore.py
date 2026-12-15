#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "shutil_work"
FIX.mkdir(parents=True, exist_ok=True)

import shutil
def main():
    src = FIX / "tree_src"; dst = FIX / "tree_dst"
    if dst.exists(): shutil.rmtree(dst)
    src.mkdir(exist_ok=True)
    (src / "keep.txt").write_text("k", encoding="utf-8")
    (src / "x.tmp").write_text("t", encoding="utf-8")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.tmp"))
    assert (dst / "keep.txt").exists()
    assert not (dst / "x.tmp").exists()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
