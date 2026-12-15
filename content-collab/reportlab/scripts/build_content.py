#!/usr/bin/env python3
"""Assemble taxonomy + cases + example source into site/public/content/bundle.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
CASES = CONTENT / "cases"
EXAMPLES = ROOT / "examples"
OUT_DIR = ROOT / "site" / "public" / "content"
OUT_FILE = OUT_DIR / "bundle.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def verification_status(case: dict) -> str:
    v = case.get("verification", "unverified")
    if isinstance(v, dict):
        return v.get("status", "unverified")
    return str(v)


def main() -> None:
    taxonomy = load_json(CONTENT / "taxonomy.json")
    versions_raw = load_json(CONTENT / "versions.json")
    refs = load_json(CONTENT / "refs.json")

    # Site expects package -> version string map
    if isinstance(versions_raw.get("packages"), dict):
        versions = {k: str(v) for k, v in versions_raw["packages"].items()}
        versions["python"] = versions_raw.get("python", ">=3.11")
    else:
        versions = versions_raw

    cases = []
    for path in sorted(CASES.glob("*.json")):
        case = load_json(path)
        example_path = EXAMPLES / f"{case['id'].replace('-', '_')}.py"
        if not example_path.exists():
            raise SystemExit(f"missing example for {case['id']}: {example_path}")
        case = dict(case)
        case["code"] = example_path.read_text(encoding="utf-8")
        case["verification_status"] = verification_status(case)
        cases.append(case)

    domain_ids = {d["id"] for d in taxonomy}
    for case in cases:
        if case["domain"] not in domain_ids:
            raise SystemExit(f"unknown domain in {case['id']}: {case['domain']}")
        groups = {g[0] for d in taxonomy if d["id"] == case["domain"] for g in d["groups"]}
        if case["group"] not in groups:
            raise SystemExit(f"unknown group in {case['id']}: {case['group']}")
        for ref in case.get("refs", []):
            if ref not in refs:
                raise SystemExit(f"unknown ref '{ref}' in {case['id']}")

    stats = {
        "cases": len(cases),
        "local": sum(1 for c in cases if c["verification_status"] == "local"),
        "external": sum(1 for c in cases if c["verification_status"] == "external"),
        "unverified": sum(1 for c in cases if c["verification_status"] == "unverified"),
        "basic": sum(1 for c in cases if c.get("level") == "basic"),
        "mock": sum(1 for c in cases if c["verification_status"] == "mock"),
        "partial": sum(1 for c in cases if c["verification_status"] == "partial"),
        "formal": sum(1 for c in cases if c["verification_status"] == "formal"),
        "analysis": sum(1 for c in cases if c["verification_status"] == "analysis"),
    }

    meta_path = CONTENT / "meta.json"
    meta = load_json(meta_path) if meta_path.exists() else {}
    title = meta.get("title", "Operation Gallery")
    description = meta.get("description") or meta.get("blurb") or ""

    bundle = {
        "generated": True,
        "title": title,
        "description": description,
        "taxonomy": taxonomy,
        "versions": versions,
        "refs": refs,
        "cases": cases,
        "stats": stats,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_FILE} ({len(cases)} cases, local={stats['local']})")


if __name__ == "__main__":
    main()
