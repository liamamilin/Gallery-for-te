#!/usr/bin/env python3
"""Install, run examples, save logs, rebuild bundle for a list of galleries."""
from __future__ import annotations

import json
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV_ROOT = Path("/tmp/gallery-batch-venvs")

PACKAGES = [
    "product-ops/spacy",
    "product-ops/graphviz",
    "infra-ops/psutil",
    "infra-ops/dnspython",
    "infra-ops/socket",
    "infra-ops/zipfile",
    "infra-ops/docker",
    "automation/shutil",
    "automation/celery",
    "automation/apscheduler",
    "automation/email",
    "automation/prefect",
    "security-gov/pip-audit",
    "security-gov/hashlib",
    "security-gov/secrets",
    "security-gov/cryptography",
    "security-gov/presidio-analyzer",
    "ai-ml-engineering/diffusers",
    "ai-ml-engineering/librosa",
    "ai-ml-engineering/opencv-python",
]


def run(cmd, **kw):
    print("+", " ".join(map(str, cmd)))
    return subprocess.run(cmd, **kw)


def ensure_venv(pkg: str) -> Path:
    VENV_ROOT.mkdir(parents=True, exist_ok=True)
    name = pkg.replace("/", "__")
    vdir = VENV_ROOT / name
    if not (vdir / "bin" / "python").exists():
        venv.create(vdir, with_pip=True)
        run([str(vdir / "bin" / "pip"), "install", "-U", "pip", "wheel"], check=False)
    return vdir


def main():
    only = sys.argv[1:] or PACKAGES
    summary = {}
    for rel in only:
        dest = ROOT / rel
        if not dest.exists():
            print("MISSING", rel)
            continue
        print("\n====", rel, "====")
        vdir = ensure_venv(rel)
        py = str(vdir / "bin" / "python")
        pip = str(vdir / "bin" / "pip")
        req = dest / "requirements.txt"
        text = req.read_text(encoding="utf-8").strip() if req.exists() else ""
        if text and not text.startswith("#"):
            r = run([pip, "install", "-r", str(req)], cwd=dest)
            if r.returncode != 0:
                print("WARN: pip install failed for", rel)
        # optional extras
        if "presidio" in rel:
            run([py, "-m", "spacy", "download", "en_core_web_lg"], cwd=dest)  # may fail; try sm
            run([py, "-m", "spacy", "download", "en_core_web_sm"], cwd=dest)

        log_dir = dest / "reports" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for script in sorted((dest / "examples").glob("*.py")):
            if script.name.startswith("_"):
                continue
            log = log_dir / f"{script.stem}.log"
            p = run([py, str(script)], cwd=dest, capture_output=True, text=True)
            log.write_text(
                f"exit={p.returncode}\nSTDOUT:\n{p.stdout}\nSTDERR:\n{p.stderr}\n",
                encoding="utf-8",
            )
            ok = p.returncode == 0
            skipped = "SKIP" in (p.stdout or "") or "SKIP" in (p.stderr or "")
            results.append({"script": script.name, "ok": ok, "skip": skipped, "code": p.returncode})
            print(f"  {script.name}: exit={p.returncode} skip={skipped}")

        # build content with system python (no deps needed)
        b = run([sys.executable, str(dest / "scripts" / "build_content.py")], cwd=dest, capture_output=True, text=True)
        build_ok = b.returncode == 0
        if not build_ok:
            print("BUILD FAIL", b.stderr or b.stdout)
        summary[rel] = {
            "build_ok": build_ok,
            "cases": len(results),
            "ok": sum(1 for r in results if r["ok"]),
            "failed": [r["script"] for r in results if not r["ok"]],
            "skipped": [r["script"] for r in results if r["skip"]],
        }

    out = ROOT / "reports" / "verify-batch-ops.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("\nWrote", out)
    for k, v in summary.items():
        print(f"{k}: build={v['build_ok']} ok={v['ok']}/{v['cases']} failed={v['failed']}")


if __name__ == "__main__":
    main()
