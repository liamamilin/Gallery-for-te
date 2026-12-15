#!/usr/bin/env python3
"""逐个运行 examples/*.py，要求退出码 0 且最后一行为 PASS；结果写入 reports/verify_run.json。"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    results = []
    for path in sorted((ROOT / "examples").glob("*.py")):
        if path.name.startswith("_"):
            continue
        t0 = time.monotonic()
        proc = subprocess.run(
            [sys.executable, str(path)],
            capture_output=True,
            text=True,
            timeout=180,
            cwd=str(ROOT),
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
            }
        )
        print(f"{'OK  ' if ok else 'FAIL'} {path.name} ({results[-1]['seconds']}s)")
        if not ok:
            if proc.stdout.strip():
                print("STDOUT:", proc.stdout.strip()[-500:])
            if proc.stderr.strip():
                print("STDERR:", proc.stderr.strip()[-500:])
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
