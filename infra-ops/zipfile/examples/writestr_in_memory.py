#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    zpath = FIX / "mem.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("note.txt", "hello")
    with zipfile.ZipFile(zpath) as zf:
        print(zf.read("note.txt"))
        assert zf.read("note.txt") == b"hello"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
