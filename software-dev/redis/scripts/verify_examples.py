#!/usr/bin/env python3
"""形式验证：仅对 examples/*.py 做 py_compile 语法检查，不实跑（重依赖/服务/GUI）。"""
from __future__ import annotations

import json
import py_compile
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    results = []
    for path in sorted((ROOT / "examples").glob("*.py")):
        t0 = time.monotonic()
        err = None
        try:
            py_compile.compile(str(path), doraise=True)
            ok = True
        except py_compile.PyCompileError as e:
            ok = False
            err = str(e)
        results.append(
            {
                "example": path.name,
                "ok": ok,
                "mode": "py_compile",
                "seconds": round(time.monotonic() - t0, 3),
                "error": err,
            }
        )
        print(f"{'OK  ' if ok else 'FAIL'} {path.name} (syntax-only)")
        if err:
            print(" ", err[:400])
    report = {
        "mode": "formal_syntax_only",
        "note": "未实跑；仅 python -m py_compile。状态保持 formal。",
        "python": sys.version.split()[0],
        "passed": sum(r["ok"] for r in results),
        "total": len(results),
        "results": results,
    }
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "verify_run.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{report['passed']}/{report['total']} syntax-ok (formal; python {report['python']})")
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
