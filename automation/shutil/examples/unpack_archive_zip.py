#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "shutil_work"
FIX.mkdir(parents=True, exist_ok=True)

import shutil
def main():
    src = FIX / "u_src"; src.mkdir(exist_ok=True)
    (src / "a.txt").write_text("a", encoding="utf-8")
    arch = shutil.make_archive(str(FIX / "u_arch"), "zip", root_dir=src)
    dest = FIX / "u_dest"
    if dest.exists(): shutil.rmtree(dest)
    dest.mkdir()
    shutil.unpack_archive(arch, extract_dir=dest)
    assert (dest / "a.txt").read_text(encoding="utf-8") == "a"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
