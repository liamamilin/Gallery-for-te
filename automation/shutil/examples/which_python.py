#!/usr/bin/env python3
import shutil, sys
def main():
    p = shutil.which("python3") or shutil.which("python")
    print("which=", p, "executable=", sys.executable)
    assert p or sys.executable
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
