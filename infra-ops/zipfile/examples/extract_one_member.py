#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    zpath = FIX / "one.zip"
    out = FIX / "extract_out"
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("hi.txt", "hi")
    with zipfile.ZipFile(zpath) as zf:
        zf.extract("hi.txt", path=out)
    text = (out / "hi.txt").read_text(encoding="utf-8")
    print(text)
    assert text == "hi"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
