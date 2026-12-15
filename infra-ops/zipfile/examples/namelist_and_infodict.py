#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    zpath = FIX / "list.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("x.bin", b"12345")
    with zipfile.ZipFile(zpath) as zf:
        print("names=", zf.namelist())
        for info in zf.infolist():
            print("name=", info.filename, "file_size=", info.file_size)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
