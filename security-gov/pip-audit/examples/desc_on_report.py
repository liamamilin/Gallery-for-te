"""--desc on 输出含描述。"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", str(ROOT / "fixtures" / "requirements_vuln.txt"),
         "--desc", "on", "--progress-spinner", "off"],
        capture_output=True, text=True,
    )
    out = proc.stdout + proc.stderr
    print(out[:700])
    assert proc.returncode != 0 and len(out) > 50
    print("PASS")

if __name__ == "__main__":
    main()
