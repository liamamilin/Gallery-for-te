"""空 requirements 退出码 0。"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", str(ROOT / "fixtures" / "requirements_clean.txt"),
         "--progress-spinner", "off"],
        capture_output=True, text=True,
    )
    print("exit", proc.returncode)
    print((proc.stdout or proc.stderr)[:400])
    assert proc.returncode == 0
    print("PASS")

if __name__ == "__main__":
    main()
