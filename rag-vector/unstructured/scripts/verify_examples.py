#!/usr/bin/env python3
"""Run examples/*.py (skip _*.py); require exit 0 and final PASS line."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    results = []
    log_dir = ROOT / "reports" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    timeout = int(__import__("os").environ.get("GALLERY_VERIFY_TIMEOUT", "300"))
    for path in sorted((ROOT / "examples").glob("*.py")):
        if path.name.startswith("_"):
            continue
        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                [sys.executable, str(path)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(ROOT),
            )
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or "") + "\nTIMEOUT"
            (log_dir / f"{path.stem}.log").write_text(out, encoding="utf-8")
            results.append({"example": path.name, "ok": False, "returncode": -1, "seconds": timeout, "stderr_tail": ["TIMEOUT"]})
            print(f"FAIL {path.name} (timeout)")
            continue
        (log_dir / f"{path.stem}.log").write_text(
            proc.stdout + (("\n" + proc.stderr) if proc.stderr else ""), encoding="utf-8"
        )
        lines = proc.stdout.strip().splitlines()
        ok = proc.returncode == 0 and bool(lines) and lines[-1] == "PASS"
        results.append(
            {
                "example": path.name,
                "ok": ok,
                "returncode": proc.returncode,
                "seconds": round(time.monotonic() - t0, 2),
                "stderr_tail": proc.stderr.strip().splitlines()[-3:] if proc.stderr.strip() else [],
                "partial": any("PARTIAL" in ln for ln in lines),
            }
        )
        print(f"{'OK  ' if ok else 'FAIL'} {path.name} ({results[-1]['seconds']}s)")
    report = {
        "python": sys.version.split()[0],
        "passed": sum(r["ok"] for r in results),
        "total": len(results),
        "results": results,
    }
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "verify_run.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{report['passed']}/{report['total']} passed (python {report['python']})")
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
