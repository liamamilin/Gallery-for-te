#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "shutil_work"
FIX.mkdir(parents=True, exist_ok=True)

import shutil
def main():
    src = FIX / "src.txt"; dst = FIX / "dst.txt"
    src.write_text("copied", encoding="utf-8")
    shutil.copy2(src, dst)
    assert dst.read_text(encoding="utf-8") == "copied"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
