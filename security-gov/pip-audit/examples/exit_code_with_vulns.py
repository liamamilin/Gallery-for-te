"""有漏洞时退出码为 1。"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", str(ROOT / "fixtures" / "requirements_vuln.txt"),
         "--progress-spinner", "off"],
        capture_output=True, text=True,
    )
    print("exit", proc.returncode)
    assert proc.returncode == 1
    print("PASS")

if __name__ == "__main__":
    main()
