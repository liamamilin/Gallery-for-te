#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    zpath = FIX / "ok.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("a", "data")
    with zipfile.ZipFile(zpath) as zf:
        bad = zf.testzip()
        print("testzip=", bad)
        assert bad is None
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
