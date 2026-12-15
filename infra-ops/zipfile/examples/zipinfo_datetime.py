#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    zpath = FIX / "info.zip"
    info = zipfile.ZipInfo("t.txt", date_time=(2026, 12, 15, 12, 0, 0))
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr(info, "x")
    with zipfile.ZipFile(zpath) as zf:
        i = zf.getinfo("t.txt")
        print("date_time=", i.date_time)
        assert i.date_time[0] == 2026
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
