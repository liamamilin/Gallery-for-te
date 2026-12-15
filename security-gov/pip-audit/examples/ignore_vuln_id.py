"""收集漏洞 ID 后全部 --ignore-vuln。"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "fixtures" / "requirements_vuln.txt"

def run(extra):
    return subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", str(REQ), "--format", "json",
         "--progress-spinner", "off", *extra],
        capture_output=True, text=True,
    )

def main() -> None:
    data = json.loads(run([]).stdout)
    vuln_ids = []
    items = data if isinstance(data, list) else (data.get("dependencies") or [])
    for dep in items:
        for v in dep.get("vulns", []) or dep.get("vulnerabilities", []) or []:
            vid = v.get("id")
            if vid:
                vuln_ids.append(vid)
    print("found", len(vuln_ids), vuln_ids[:3])
    assert vuln_ids
    flags = []
    for vid in vuln_ids:
        flags.extend(["--ignore-vuln", vid])
    ignored = run(flags)
    print("ignored returncode", ignored.returncode)
    assert ignored.returncode == 0
    print("PASS")

if __name__ == "__main__":
    main()
