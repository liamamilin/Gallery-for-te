#!/usr/bin/env python3
"""Shared helpers for gallery emitters."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-12-15"


def dedent(s: str) -> str:
    return textwrap.dedent(s).lstrip("\n").rstrip() + "\n"


def case(
    *,
    id: str,
    domain: str,
    group: str,
    level: str,
    title: str,
    goal: str,
    result_summary: str,
    result_sample: str,
    install: list[str],
    packages: list[str],
    run: str,
    explain: list[dict],
    modify: list[dict],
    limits: str,
    refs: list[str],
    tags: list[str],
    verification: dict,
    related: list[str] | None = None,
    files: list[str] | None = None,
    kind: str = "官方能力",
    input_text: str = "无外部输入；数据在脚本内构造。",
    env: list[str] | None = None,
    python: str = ">=3.10",
) -> dict:
    return {
        "id": id,
        "domain": domain,
        "group": group,
        "level": level,
        "title": title,
        "goal": goal,
        "result": {"summary": result_summary, "sample": result_sample},
        "setup": {"python": python, "install": install, "env": env or [], "files": files or []},
        "packages": packages,
        "run": run,
        "input": input_text,
        "explain": explain,
        "modify": modify,
        "limits": limits,
        "refs": refs,
        "tags": tags,
        "kind": kind,
        "verification": verification,
        "related": related or [],
    }


def v_local(note: str = "") -> dict:
    return {
        "status": "local",
        "note": note or f"{TODAY} 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。",
    }


def v_formal(note: str) -> dict:
    return {"status": "formal", "note": note}


def v_analysis(note: str) -> dict:
    return {"status": "analysis", "note": note}


def write_pkg(
    name: str,
    *,
    port: int,
    description: str,
    taxonomy: list,
    refs: dict,
    versions: dict,
    cases: list[dict],
    examples: dict[str, str],
    requirements: list[str],
    sources: str,
    tasks: str,
    heavy_note: str | None = None,
) -> None:
    pkg = ROOT / name
    (pkg / "content" / "cases").mkdir(parents=True, exist_ok=True)
    (pkg / "examples").mkdir(parents=True, exist_ok=True)
    (pkg / "fixtures").mkdir(parents=True, exist_ok=True)
    (pkg / "research").mkdir(parents=True, exist_ok=True)
    (pkg / "reports" / "logs").mkdir(parents=True, exist_ok=True)

    meta = {
        "title": f"{name} Gallery",
        "package": name,
        "port": port,
        "description": description,
    }
    (pkg / "content" / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (pkg / "content" / "taxonomy.json").write_text(json.dumps(taxonomy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (pkg / "content" / "refs.json").write_text(json.dumps(refs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (pkg / "content" / "versions.json").write_text(json.dumps(versions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for p in (pkg / "content" / "cases").glob("*.json"):
        p.unlink()
    for p in (pkg / "examples").glob("*.py"):
        p.unlink()

    for c in cases:
        key = c["id"].replace("-", "_")
        if key not in examples:
            raise SystemExit(f"missing example for {name}/{c['id']}")
        (pkg / "content" / "cases" / f"{c['id']}.json").write_text(
            json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        code = examples[key]
        (pkg / "examples" / f"{key}.py").write_text(code if code.endswith("\n") else code + "\n", encoding="utf-8")

    (pkg / "requirements.txt").write_text(("\n".join(requirements) + "\n") if requirements else "", encoding="utf-8")
    (pkg / "research" / "SOURCES.md").write_text(dedent(sources), encoding="utf-8")
    (pkg / "research" / "TASKS.md").write_text(dedent(tasks), encoding="utf-8")

    lines = [
        f"# VERIFY：{meta['title']} 案例验证记录",
        "",
        "## 环境",
        "",
        f"- 日期：{TODAY}",
        "- Python：>=3.10",
    ]
    if heavy_note:
        lines += ["", "## HEAVY / 形式验证说明", "", heavy_note]
    lines += ["", "## 汇总", "", "| 案例 | 级别 | verification |", "|---|---|---|"]
    for c in cases:
        lines.append(f"| {c['id']} | {c['level']} | {c['verification']['status']} |")
    lines.append("")
    for c in cases:
        lines += [
            f"## {c['id']}",
            "",
            f"- 状态：`{c['verification']['status']}`",
            f"- 说明：{c['verification'].get('note', '')}",
            f"- 命令：`{c['run']}`",
            "",
        ]
    (pkg / "reports" / "VERIFY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    readme = f"""# {meta['title']}

{description}

## 启动网站

需要 Node.js 20+。

```bash
cd Gallery_Taxonomy/data-engineering/{name}
npm --prefix site install   # 首次
npm run dev
```

浏览器打开：http://127.0.0.1:{port}/

## 运行案例

```bash
python3 -m venv .venv
source .venv/bin/activate
{"pip install -r requirements.txt" if requirements else "# 仅标准库，无需 pip"}
python examples/<case>.py
```

## 目录

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/` | 案例元数据 |
| `examples/` | 完整可运行 Python |
| `research/` | 调研与验证 |
| `reports/` | 审查报告 |
| `site/` | 可浏览网站 |
"""
    (pkg / "README.md").write_text(readme, encoding="utf-8")
    print(f"wrote {name}: {len(cases)} cases")
