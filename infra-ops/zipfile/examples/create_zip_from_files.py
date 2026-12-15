#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    a, b = FIX / "a.txt", FIX / "b.txt"
    a.write_text("A", encoding="utf-8"); b.write_text("B", encoding="utf-8")
    zpath = FIX / "two.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.write(a, arcname="a.txt"); zf.write(b, arcname="b.txt")
    with zipfile.ZipFile(zpath) as zf:
        print(zf.namelist())
        assert set(zf.namelist()) == {"a.txt", "b.txt"}
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
