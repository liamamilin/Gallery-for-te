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
    ("info-knowledge", "信息与知识管理"),
    ("content-collab", "内容生产与协作"),
    ("product-ops", "产品设计与运营"),
    ("data-engineering", "数据工程与分析"),
    ("software-dev", "软件与应用开发"),
    ("infra-ops", "计算环境与基础设施"),
    ("automation", "自动化与系统集成"),
    ("security-gov", "安全隐私与治理"),
    ("ai-ml-engineering", "AI 与机器学习工程"),
]

DESCRIPTIONS = {
    "torch": "PyTorch：张量计算与神经网络框架，支撑 GPU/CPU 上的模型定义、训练与推理。",
    "transformers": "Hugging Face Transformers：加载、运行与微调主流预训练语言模型与多模态模型。",
    "tokenizers": "Hugging Face Tokenizers：高性能分词与编解码，把文本变成模型可用的 token。",
    "datasets": "Hugging Face Datasets：加载、清洗、映射与切分训练/评测数据。",
    "safetensors": "SafeTensors：安全、快速的模型权重存取格式，替代不安全的 pickle 权重。",
    "accelerate": "Hugging Face Accelerate：用同一套训练代码切换单机/多卡、混合精度与分布式。",
    "peft": "PEFT：LoRA 等参数高效微调，在少改原模型权重的前提下适配下游任务。",
    "trl": "TRL：面向 SFT、DPO、GRPO 等大模型后训练与对齐流程。",
    "bitsandbytes": "bitsandbytes：8bit/4bit 量化与显存优化，降低大模型加载与训练成本（通常需 CUDA）。",
    "openai": "OpenAI Python SDK：调用 Chat Completions、Embeddings、Tools 等 OpenAI 兼容接口。",
    "anthropic": "Anthropic SDK：调用 Claude 对话、工具与流式输出接口。",
    "google-genai": "Google GenAI SDK：调用 Gemini 文本、多模态与生成接口。",
    "ollama": "Ollama：在本机拉取并运行开源模型，提供原生 API 与 OpenAI 兼容端点。",
    "litellm": "LiteLLM：用统一 completion 接口对接多家模型供应商，并支持路由、回退与重试。",
    "pydantic": "Pydantic：用类型注解定义数据结构并做运行时校验，是 LLM 结构化输入输出的基础。",
    "instructor": "Instructor：让 LLM 直接返回经 Pydantic 校验的结构化对象，并支持失败重试。",
    "tiktoken": "tiktoken：按模型编码计算与截断 token，用于上下文预算与计费估算。",
    "tenacity": "Tenacity：声明式重试与退避，处理 API 抖动、限流与瞬时失败。",
    "jsonschema": "jsonschema：按 JSON Schema 校验字典/配置，常用于工具参数与 API 载荷检查。",
    "rapidfuzz": "RapidFuzz：高速模糊字符串匹配，用于检索纠错、近义路由与去重。",
    "sentence-transformers": "Sentence Transformers：文本向量化、语义相似度与 Cross-Encoder 重排。",
    "qdrant-client": "Qdrant 客户端：写入、检索与过滤向量，搭建本地或远端向量库。",
    "chromadb": "Chroma：轻量向量数据库，适合本地 RAG 原型与嵌入检索。",
    "pymilvus": "PyMilvus：Milvus/Milvus Lite 客户端，管理大规模向量集合与相似度搜索。",
    "llama-index": "LlamaIndex：文档接入、索引与查询引擎，快速搭建 RAG 应用。",
    "pymupdf": "PyMuPDF：读写 PDF，抽取文本、图片、目录与页面结构。",
    "python-docx": "python-docx：创建与解析 Word（.docx）段落、表格与样式。",
    "unstructured": "Unstructured：把 PDF/HTML/文本等多种文档切成可用元素，服务 RAG 入库。",
    "langchain": "LangChain：LLM 应用组件库，覆盖 Agent、工具、检索与链式编排。",
    "langgraph": "LangGraph：用状态图编排 Agent 工作流，支持分支、循环、并行与人工介入。",
    "mcp": "MCP Python SDK：实现 Model Context Protocol 的工具/资源服务与客户端调用。",
    "pydantic-ai": "PydanticAI：类型安全的 Agent 框架，强调依赖注入与结构化结果。",
    "smolagents": "Smolagents：轻量 Agent 运行时，支持代码执行型与工具调用型智能体。",
    "crewai": "CrewAI：多 Agent 角色协作与任务编排，适合分工流水线。",
    "dspy": "DSPy：把 LLM 程序写成可组合模块，并用优化器改进提示与权重。",
    "fastapi": "FastAPI：高性能异步 Web 框架，适合暴露 AI 服务 HTTP API。",
    "uvicorn": "Uvicorn：ASGI 服务器，用于运行 FastAPI/Starlette 等异步应用。",
    "httpx": "HTTPX：同步/异步 HTTP 客户端，调用模型服务与内部 API。",
    "vllm": "vLLM：高吞吐 LLM 推理引擎，提供高效批量生成与 OpenAI 兼容服务。",
    "ray": "Ray：分布式任务与 Actor 运行时，用于并行推理、数据与训练作业。",
    "sse-starlette": "sse-starlette：在 Starlette/FastAPI 中输出 Server-Sent Events 流。",
    "pytest": "pytest：Python 测试框架，组织 AI 应用的单元、集成与回归测试。",
    "ragas": "Ragas：评估 RAG 质量（忠实度、相关性等），量化检索与回答表现。",
    "deepeval": "DeepEval：LLM 应用评测与断言，把生成质量写进测试流水线。",
    "langfuse": "Langfuse：追踪 LLM 调用链、延迟、成本与提示版本。",
    "mlflow": "MLflow：实验跟踪、模型登记与评测结果管理。",
    "opentelemetry": "OpenTelemetry：统一采集 traces/metrics，观测服务与 LLM 调用链路。",
    "asyncio": "asyncio：Python 异步并发原语，适合并行请求模型与 I/O 密集任务。",
    "concurrent.futures": "concurrent.futures：线程池/进程池，简化并行下载、CPU 与阻塞调用。",
    "multiprocessing": "multiprocessing：多进程并行，绕过 GIL 做 CPU 密集计算。",
    "threading": "threading：多线程并发，处理 I/O 等待与后台任务。",
    "subprocess": "subprocess：安全调用外部命令与工具进程。",
    "logging": "logging：结构化日志与分级输出，记录 Agent/服务运行过程。",
    "typing": "typing：类型注解与 Protocol/TypedDict，提升 LLM 工程代码可维护性。",
    "dataclasses": "dataclasses：轻量数据类，快速定义配置与消息结构。",
    "json": "json：JSON 编解码，处理模型输入输出与配置文件。",
    "sqlite3": "sqlite3：内置本地数据库，适合样例存储、缓存与简单 Agent 记忆。",
    "pathlib": "pathlib：面向对象的路径操作，管理数据集、权重与案例文件。",
    "contextlib": "contextlib：上下文管理工具，规范资源获取/释放与临时环境。",
    "beautifulsoup4": "Beautiful Soup：解析 HTML/XML，抽取网页结构与文本。",
    "pytesseract": "pytesseract：Tesseract OCR 的 Python 封装，识别扫描件与图片文字。",
    "langchain-text-splitters": "LangChain Text Splitters：按字符/语义规则切分长文档。",
    "feedparser": "feedparser：解析 RSS/Atom 订阅源并读取更新条目。",
    "bibtexparser": "bibtexparser：读写 BibTeX 参考文献与书目库。",
    "warcio": "warcio：读写 WARC 网页存档记录。",
    "python-pptx": "python-pptx：创建与编辑 PowerPoint 演示文稿。",
    "openpyxl": "openpyxl：读写 Excel 工作簿、工作表与单元格。",
    "pillow": "Pillow：图像打开、变换、合成与格式转换。",
    "markdown-it-py": "markdown-it-py：Markdown 解析与渲染为 HTML。",
    "reportlab": "ReportLab：用代码生成 PDF 文档与表单。",
    "moviepy": "MoviePy：剪切、拼接与导出音视频（重依赖，形式验证）。",
    "svgwrite": "svgwrite：程序化生成 SVG 矢量图。",
    "spacy": "spaCy：工业级 NLP，分词、实体与术语抽取（重依赖，形式验证）。",
    "graphviz": "Graphviz Python：生成流程图与结构图。",
    "pandas": "pandas：表格数据加载、清洗、聚合与分析。",
    "pyarrow": "PyArrow：列式内存与 Parquet/Arrow 读写。",
    "sqlalchemy": "SQLAlchemy：Python SQL 工具包与 ORM。",
    "duckdb": "DuckDB：嵌入式分析型 SQL 引擎。",
    "geopandas": "GeoPandas：地理矢量数据处理（重依赖，形式验证）。",
    "pyspark": "PySpark：分布式数据处理（重依赖，形式验证）。",
    "numpy": "NumPy：多维数组与数值计算基础。",
    "scipy": "SciPy：科学计算、抽样与统计例程。",
    "statsmodels": "statsmodels：统计模型、假设检验与影响评估。",
    "scikit-learn": "scikit-learn：经典机器学习分类、回归与聚类。",
    "matplotlib": "Matplotlib：统计图表与科学绘图。",
    "seaborn": "Seaborn：基于 Matplotlib 的统计可视化。",
    "plotly": "Plotly：交互图表与地图可视化。",
    "csv": "csv：标准库读写 CSV 与字典行。",
    "zoneinfo": "zoneinfo：标准库时区与日期窗口处理。",
    "rasterio": "rasterio：地理栅格数据读写（重依赖，形式验证）。",
    "venv": "venv：创建隔离的 Python 虚拟环境。",
    "argparse": "argparse：标准库命令行参数解析。",
    "typer": "Typer：基于类型注解的 CLI 框架。",
    "django": "Django：全栈 Web 框架（重依赖，形式验证为主）。",
    "redis": "redis-py：Redis 客户端（重依赖/需服务，形式验证）。",
    "playwright": "Playwright：浏览器自动化与端到端验收。",
    "locust": "Locust：编写用户行为的负载测试。",
    "streamlit": "Streamlit：快速构建数据应用与表单界面。",
    "gradio": "Gradio：为模型与多模态输入输出搭建演示界面。",
    "dash": "Dash：分析型仪表板与回调交互。",
    "jinja2": "Jinja2：HTML/文本模板渲染。",
    "PySide6": "PySide6：Qt 桌面 GUI（重依赖，形式验证）。",
    "tkinter": "tkinter：标准库桌面 GUI 组件。",
    "hypothesis": "Hypothesis：基于属性的生成式测试。",
    "build": "build：构建 wheel 与源码分发包。",
    "psutil": "psutil：采集进程与系统资源指标。",
    "dnspython": "dnspython：DNS 查询与解析核对。",
    "socket": "socket：标准库网络套接字与端口检测。",
    "zipfile": "zipfile：标准库 ZIP 打包与解包校验。",
    "docker": "docker SDK：操作容器与镜像（重依赖，形式验证）。",
    "shutil": "shutil：标准库高级文件复制、移动与归档。",
    "celery": "Celery：分布式任务队列（重依赖，形式验证）。",
    "apscheduler": "APScheduler：进程内定时与任务调度。",
    "email": "email：标准库构造与解析邮件及附件。",
    "prefect": "Prefect：数据/业务流程编排（重依赖，形式验证）。",
    "pip-audit": "pip-audit：检查已安装依赖的已知漏洞。",
    "hashlib": "hashlib：标准库文件哈希与完整性校验。",
    "secrets": "secrets：标准库安全随机凭据与令牌。",
    "cryptography": "cryptography：签名、证书与加密原语。",
    "presidio-analyzer": "Presidio Analyzer：识别文本中的个人信息位点。",
    "diffusers": "Diffusers：扩散模型图像/视频生成接口（重依赖，形式验证）。",
    "librosa": "librosa：音频加载、重采样与特征分析（重依赖，形式验证）。",
    "opencv-python": "OpenCV：图像与视频帧处理（重依赖，形式验证）。",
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

            meta_path = pkg_dir / "content" / "meta.json"
            title = f"{pkg} Gallery"
            # Package purpose copy is authoritative for the hero intro.
            description = DESCRIPTIONS.get(pkg, "")
            if meta_path.exists():
                try:
                    meta = json.loads(meta_path.read_text(encoding="utf-8"))
                    title = meta.get("title", title)
                except Exception:
                    pass
            if not description:
                description = f"{pkg}：完整可运行操作案例库。"

            # Inject package intro into published bundle for the shared viewer.
            bundle = json.loads(bpath.read_text(encoding="utf-8"))
            bundle["title"] = bundle.get("title") or title
            bundle["description"] = description
            (dest / "bundle.json").write_text(
                json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

            # Keep source meta in sync for local rebuilds.
            try:
                meta_obj = {}
                if meta_path.exists():
                    meta_obj = json.loads(meta_path.read_text(encoding="utf-8"))
                meta_obj["title"] = meta_obj.get("title") or title
                meta_obj["package"] = meta_obj.get("package") or pkg
                meta_obj["description"] = description
                meta_path.parent.mkdir(parents=True, exist_ok=True)
                meta_path.write_text(
                    json.dumps(meta_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
            except Exception:
                pass

            galleries.append(
                {
                    "theme": theme_id,
                    "package": pkg,
                    "title": title,
                    "description": description,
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
