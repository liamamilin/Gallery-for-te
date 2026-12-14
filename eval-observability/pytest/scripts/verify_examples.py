#!/usr/bin/env python3
"""逐个运行 examples/*.py，要求退出码 0 且最后一行为 PASS；结果写入 reports/verify_run.json。"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "reports" / "logs"


def pkg_ver(name: str) -> str:
    try:
        return version(name)
    except PackageNotFoundError:
        return "missing"


def main() -> int:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    for path in sorted((ROOT / "examples").glob("*.py")):
        t0 = time.monotonic()
        proc = subprocess.run(
            [sys.executable, str(path)],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(ROOT),
        )
        log_path = LOG_DIR / f"{path.stem}.log"
        log_path.write_text(
            (proc.stdout or "")
            + (("\n--- stderr ---\n" + proc.stderr) if (proc.stderr or "").strip() else ""),
            encoding="utf-8",
        )
        lines = (proc.stdout or "").strip().splitlines()
        ok = proc.returncode == 0 and bool(lines) and lines[-1] == "PASS"
        results.append(
            {
                "example": path.name,
                "ok": ok,
                "returncode": proc.returncode,
                "seconds": round(time.monotonic() - t0, 2),
                "log": str(log_path.relative_to(ROOT)),
                "stderr_tail": proc.stderr.strip().splitlines()[-1:] if proc.stderr.strip() else [],
            }
        )
        print(f"{'OK  ' if ok else 'FAIL'} {path.name} ({results[-1]['seconds']}s)")
    report = {
        "python": sys.version.split()[0],
        "pytest": pkg_ver("pytest"),
        "pytest-asyncio": pkg_ver("pytest-asyncio"),
        "passed": sum(r["ok"] for r in results),
        "total": len(results),
        "results": results,
    }
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "verify_run.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"{report['passed']}/{report['total']} passed "
        f"(pytest {report['pytest']}, pytest-asyncio {report['pytest-asyncio']}, python {report['python']})"
    )
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
