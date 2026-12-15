#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    zpath = FIX / "app.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("one.txt", "1")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.writestr("two.txt", "2")
    with zipfile.ZipFile(zpath) as zf:
        print(zf.namelist())
        assert zf.namelist() == ["one.txt", "two.txt"]
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
