"""pip-audit --format json。"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "fixtures" / "requirements_vuln.txt"

def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", str(REQ), "--format", "json", "--progress-spinner", "off"],
        capture_output=True, text=True,
    )
    data = json.loads(proc.stdout)
    print(type(data).__name__)
    assert "jinja2" in json.dumps(data).lower()
    print("PASS")

if __name__ == "__main__":
    main()
