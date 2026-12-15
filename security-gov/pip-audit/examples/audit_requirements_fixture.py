"""对夹具 requirements 运行 pip-audit。"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "fixtures" / "requirements_vuln.txt"

def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", str(REQ), "--progress-spinner", "off"],
        capture_output=True, text=True,
    )
    out = proc.stdout + proc.stderr
    print("returncode", proc.returncode)
    print(out[:800])
    assert proc.returncode != 0
    assert "jinja2" in out.lower()
    print("PASS")

if __name__ == "__main__":
    main()
