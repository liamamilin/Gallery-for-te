#!/usr/bin/env python3
import shutil
from pathlib import Path
def main():
    u = shutil.disk_usage(Path.cwd())
    print("total=", u.total, "used=", u.used, "free=", u.free)
    assert u.total > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
