# 大模型领域值得研究的 Python 模块清单

整理为一份统一清单，分为 7 个技术领域 + Python 标准库。

## 优先级说明

- **A**：优先研究，属于核心技术栈。
- **B**：进阶研究，根据实际开发需求深入。

---

## 一、第三方 Python 包

### 模型加载与训练

| Python 包 | 核心用途 | 优先级 |
| --- | --- | --- |
| torch | 张量计算、神经网络、GPU 运算 | A |
| transformers | 加载、运行、训练预训练模型 | A |
| tokenizers | Tokenizer 实现与文本编码 | A |
| datasets | 数据集加载、清洗、处理 | A |
| safetensors | 模型权重存储 | B |
| accelerate | 多 GPU、混合精度、分布式训练 | B |
| peft | LoRA 等参数高效微调 | B |
| trl | SFT、DPO、GRPO 等后训练 | B |
| bitsandbytes | 量化与显存优化 | B |

### 模型 API 调用

| Python 包 | 核心用途 | 优先级 |
| --- | --- | --- |
| openai | OpenAI API 调用 | A |
| anthropic | Claude API 调用 | B |
| google-genai | Gemini API 调用 | B |
| ollama | 本地模型调用 | A |
| litellm | 多模型供应商统一接口、路由与重试 | A |

### 数据处理与验证

| Python 包 | 核心用途 | 优先级 |
| --- | --- | --- |
| pydantic | 数据结构定义、类型验证 | A |
| instructor | LLM 结构化输出 | A |
| tiktoken | Token 计算与编码 | A |
| tenacity | 自动重试机制 | A |
| jsonschema | JSON Schema 数据验证 | B |
| rapidfuzz | 文本模糊匹配 | B |

### RAG 与向量检索

| Python 包 | 核心用途 | 优先级 |
| --- | --- | --- |
| sentence-transformers | Embedding、语义相似度、Reranking | A |
| qdrant-client | Qdrant 向量数据库客户端 | A |
| chromadb | Chroma 向量数据库 | B |
| pymilvus | Milvus 向量数据库客户端 | B |
| llama-index | 数据接入、索引、RAG | A |
| pymupdf | PDF 解析 | A |
| python-docx | Word 文档解析 | B |
| unstructured | 多格式文档解析 | B |

### Agent 与工作流

| Python 包 | 核心用途 | 优先级 |
| --- | --- | --- |
| langchain | LLM 应用组件与 Agent 开发 | A |
| langgraph | Agent 状态管理、图工作流 | A |
| mcp | MCP 协议 Python SDK | A |
| pydantic-ai | 类型安全的 Agent 开发 | B |
| smolagents | 轻量级 Agent 开发 | B |
| crewai | 多 Agent 协作 | B |
| dspy | 程序化设计与优化 LLM 程序 | B |

### API 服务与推理部署

| Python 包 | 核心用途 | 优先级 |
| --- | --- | --- |
| fastapi | 构建 AI 服务 API | A |
| uvicorn | ASGI 服务运行器 | A |
| httpx | 同步与异步 HTTP 请求 | A |
| vllm | 高性能 LLM 推理与服务 | A |
| ray | 分布式计算与任务调度 | B |
| sse-starlette | 服务端事件流式输出 | B |

### 评估与可观测性

| Python 包 | 核心用途 | 优先级 |
| --- | --- | --- |
| pytest | 自动化测试 | A |
| ragas | RAG 质量评估 | A |
| deepeval | LLM 应用测试与评估 | B |
| langfuse | LLM 调用追踪、成本与监控 | A |
| mlflow | 实验、模型与评估管理 | B |
| opentelemetry | 系统级可观测性 | B |

---

## 二、Python 标准库

这些不需要额外安装，但在大模型工程中值得掌握。

| Python 模块 | 核心用途 | 重要程度 |
| --- | --- | --- |
| asyncio | 异步编程、并发任务 | A |
| concurrent.futures | 线程池、进程池 | A |
| multiprocessing | 多进程计算 | B |
| threading | 多线程 | B |
| subprocess | 调用外部程序、执行命令 | A |
| logging | 日志管理 | A |
| typing | 类型系统与类型注解 | A |
| dataclasses | 数据类定义 | B |
| json | JSON 数据处理 | A |
| sqlite3 | 本地数据库 | B |
| pathlib | 文件系统与路径操作 | A |
| contextlib | 上下文管理、资源生命周期 | B |
