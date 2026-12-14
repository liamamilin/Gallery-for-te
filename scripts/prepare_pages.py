#!/usr/bin/env python3
"""Assemble static GitHub Pages site into _site/."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"
OUT = ROOT / "_site"
PROGRESS = ROOT / "PROGRESS.md"

THEMES = [
    ("model-loading-training", "模型加载与训练"),
    ("model-api", "模型 API 调用"),
    ("data-validation", "数据处理与验证"),
    ("rag-vector", "RAG 与向量检索"),
    ("agent-workflows", "Agent 与工作流"),
    ("api-serving", "API 服务与推理部署"),
    ("eval-observability", "评估与可观测性"),
    ("stdlib", "Python 标准库"),
]

DESCRIPTIONS = {
    "torch": "张量计算、神经网络、GPU 运算",
    "transformers": "加载、运行、训练预训练模型",
    "tokenizers": "Tokenizer 实现与文本编码",
    "datasets": "数据集加载、清洗、处理",
    "safetensors": "模型权重存储",
    "accelerate": "多 GPU、混合精度、分布式训练",
    "peft": "LoRA 等参数高效微调",
    "trl": "SFT、DPO、GRPO 等后训练",
    "bitsandbytes": "量化与显存优化",
    "openai": "OpenAI API 调用",
    "anthropic": "Claude API 调用",
    "google-genai": "Gemini API 调用",
    "ollama": "本地模型调用",
    "litellm": "多模型供应商统一接口、路由与重试",
    "pydantic": "数据结构定义、类型验证",
    "instructor": "LLM 结构化输出",
    "tiktoken": "Token 计算与编码",
    "tenacity": "自动重试机制",
    "jsonschema": "JSON Schema 数据验证",
    "rapidfuzz": "文本模糊匹配",
    "sentence-transformers": "Embedding、语义相似度、Reranking",
    "qdrant-client": "Qdrant 向量数据库客户端",
    "chromadb": "Chroma 向量数据库",
    "pymilvus": "Milvus 向量数据库客户端",
    "llama-index": "数据接入、索引、RAG",
    "pymupdf": "PDF 解析",
    "python-docx": "Word 文档解析",
    "unstructured": "多格式文档解析",
    "langchain": "LLM 应用组件与 Agent 开发",
    "langgraph": "Agent 状态管理、图工作流",
    "mcp": "MCP 协议 Python SDK",
    "pydantic-ai": "类型安全的 Agent 开发",
    "smolagents": "轻量级 Agent 开发",
    "crewai": "多 Agent 协作",
    "dspy": "程序化设计与优化 LLM 程序",
    "fastapi": "构建 AI 服务 API",
    "uvicorn": "ASGI 服务运行器",
    "httpx": "同步与异步 HTTP 请求",
    "vllm": "高性能 LLM 推理与服务",
    "ray": "分布式计算与任务调度",
    "sse-starlette": "服务端事件流式输出",
    "pytest": "自动化测试",
    "ragas": "RAG 质量评估",
    "deepeval": "LLM 应用测试与评估",
    "langfuse": "LLM 调用追踪、成本与监控",
    "mlflow": "实验、模型与评估管理",
    "opentelemetry": "系统级可观测性",
    "asyncio": "异步编程、并发任务",
    "concurrent.futures": "线程池、进程池",
    "multiprocessing": "多进程计算",
    "threading": "多线程",
    "subprocess": "调用外部程序、执行命令",
    "logging": "日志管理",
    "typing": "类型系统与类型注解",
    "dataclasses": "数据类定义",
    "json": "JSON 数据处理",
    "sqlite3": "本地数据库",
    "pathlib": "文件系统与路径操作",
    "contextlib": "上下文管理、资源生命周期",
}


def load_priorities() -> dict[str, str]:
    out: dict[str, str] = {}
    if not PROGRESS.exists():
        return out
    for line in PROGRESS.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| ([^|]+) \| ([^|]+) \| ([AB]) \|", line)
        if m:
            out[m.group(2).strip()] = m.group(3)
    return out


def bundle_path(theme: str, pkg: str) -> Path:
    return ROOT / theme / pkg / "site" / "public" / "content" / "bundle.json"


def case_count(theme: str, pkg: str, bundle: Path) -> int:
    if bundle.exists():
        try:
            data = json.loads(bundle.read_text(encoding="utf-8"))
            if isinstance(data.get("stats"), dict) and "cases" in data["stats"]:
                return int(data["stats"]["cases"])
            if isinstance(data.get("cases"), list):
                return len(data["cases"])
        except Exception:
            pass
    cases_dir = ROOT / theme / pkg / "content" / "cases"
    if cases_dir.exists():
        return len(list(cases_dir.glob("*.json")))
    return 0


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # Copy static pages shell
    for name in ("index.html", "index.css", "index.js"):
        shutil.copy2(PAGES / name, OUT / name)
    gallery_src = PAGES / "gallery"
    gallery_dst = OUT / "gallery"
    shutil.copytree(gallery_src, gallery_dst)

    priorities = load_priorities()
    galleries = []
    missing = []

    for theme_id, _theme_name in THEMES:
        theme_dir = ROOT / theme_id
        if not theme_dir.exists():
            continue
        for pkg_dir in sorted(theme_dir.iterdir()):
            if not pkg_dir.is_dir() or pkg_dir.name.startswith(("_", ".")):
                continue
            pkg = pkg_dir.name
            bpath = bundle_path(theme_id, pkg)
            if not bpath.exists():
                # langchain or others might still have cases; skip if neither
                if not (pkg_dir / "content" / "cases").exists():
                    continue
                missing.append(f"{theme_id}/{pkg}")
                continue

            dest = OUT / "artifacts" / theme_id / pkg
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy2(bpath, dest / "bundle.json")

            meta_path = pkg_dir / "content" / "meta.json"
            title = f"{pkg} Gallery"
            if meta_path.exists():
                try:
                    title = json.loads(meta_path.read_text(encoding="utf-8")).get("title", title)
                except Exception:
                    pass

            galleries.append(
                {
                    "theme": theme_id,
                    "package": pkg,
                    "title": title,
                    "description": DESCRIPTIONS.get(pkg, title),
                    "priority": priorities.get(pkg, "?"),
                    "cases": case_count(theme_id, pkg, bpath),
                    "href": f"./gallery/?theme={theme_id}&pkg={pkg}",
                }
            )

    payload = {
        "generated": True,
        "repo": "Gallery-for-te",
        "themes": [{"id": tid, "name": name} for tid, name in THEMES],
        "galleries": galleries,
    }
    (OUT / "galleries.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Keep a nojekyll file for GitHub Pages
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    print(f"wrote {OUT} galleries={len(galleries)} missing_bundle={len(missing)}")
    if missing:
        print("missing bundles:")
        for item in missing[:30]:
            print(" -", item)


if __name__ == "__main__":
    main()
