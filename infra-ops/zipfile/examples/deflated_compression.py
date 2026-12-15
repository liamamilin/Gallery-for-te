#!/usr/bin/env python3

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

import zipfile
def main():
    zpath = FIX / "def.zip"
    payload = ("hello-world-" * 200).encode()
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("big.txt", payload)
    with zipfile.ZipFile(zpath) as zf:
        i = zf.getinfo("big.txt")
        print("file_size=", i.file_size, "compress_size=", i.compress_size, "type=", i.compress_type)
        assert i.compress_type == zipfile.ZIP_DEFLATED
        assert i.compress_size < i.file_size
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
