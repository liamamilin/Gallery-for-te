"""对本地 pyproject 路径审计（必要时回退 -r）。"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROJ = ROOT / "fixtures" / "local_proj"

def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pip_audit", str(PROJ), "--progress-spinner", "off"],
        capture_output=True, text=True,
    )
    out = proc.stdout + proc.stderr
    print("returncode", proc.returncode)
    print(out[:600])
    if proc.returncode not in (0, 1) or "jinja2" not in out.lower():
        # try --project / -r fallbacks across versions
        for args in (
            ["--project", str(PROJ)],
            ["-r", str(ROOT / "fixtures" / "requirements_vuln.txt")],
        ):
            proc = subprocess.run(
                [sys.executable, "-m", "pip_audit", *args, "--progress-spinner", "off"],
                capture_output=True, text=True,
            )
            out = proc.stdout + proc.stderr
            print("alt", args[0], "code", proc.returncode)
            if "jinja2" in out.lower():
                break
    assert "jinja2" in out.lower()
    print("PASS")

if __name__ == "__main__":
    main()
