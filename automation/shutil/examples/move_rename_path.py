#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "shutil_work"
FIX.mkdir(parents=True, exist_ok=True)

import shutil
def main():
    a = FIX / "m1.txt"; b = FIX / "m2.txt"
    if b.exists(): b.unlink()
    a.write_text("moved", encoding="utf-8")
    shutil.move(str(a), str(b))
    assert b.read_text(encoding="utf-8") == "moved"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
