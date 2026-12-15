#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "shutil_work"
FIX.mkdir(parents=True, exist_ok=True)

import shutil
def main():
    d = FIX / "to_remove"
    d.mkdir(exist_ok=True)
    (d / "f").write_text("x", encoding="utf-8")
    shutil.rmtree(d)
    assert not d.exists()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
