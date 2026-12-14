# 第一轮调研整合（主 Agent）

整合来源：

- [调研 A：Agent 开发](b813ec25-fe13-476a-8407-2e58b306b897) → `research/agent-a-agents/REPORT.md`
- [调研 B：RAG 知识库](620eda87-678f-4422-b86f-a25a8ab156d3) → `research/agent-b-rag/REPORT.md`
- [调研 C：文档信息提取](634f8598-03aa-4528-9b31-41dad3f456a3) → `research/agent-c-extraction/REPORT.md`
- [调研 D：工作流状态控制](551f3b62-ac7a-4ef3-b9f6-71897fe3059c) → `research/agent-d-workflows/REPORT.md`
- [调研 E：数据工具多模态](0434f924-667c-4828-bb20-c3dc2be006e7) → `research/agent-e-data-multimodal/REPORT.md`
- [调研 F：通用质量生态](3e39e76e-83b1-430e-a9d2-7021688e9e23) → `research/agent-f-common-quality/REPORT.md`

并行方式：同轮同时启动 6 个 background Task；各自独立写 REPORT，未改公共网站文件。

## 统一分类

已写入 `content/taxonomy.json`：6 个 outcome 域 + 1 个 common 域；相对 Ops 扩展了 agents/workflows/rag/data 的二级 group。

## 验证口径（本机）

见 `content/LOCAL_MODEL.md`：默认 `qwen3.5:9b-mlx`（Ollama OpenAI 兼容），Embedding 用 `bge-m3` / `nomic-embed-text`。

## 跨报告冲突裁定

| 冲突点 | 裁定 |
|---|---|
| V1 `retrieval` vs Ops `rag` | 用 **`rag`** |
| HITL：agents middleware vs workflows interrupt | Agent 工具审批 → `agents/controlled`；图级 interrupt → `workflows/hitl`；互链 related |
| 纯 `@tool` / fallback / stream | 放 **`common`**；带完整 Agent 循环的放 agents |
| Ops LCEL `RunnableParallel` | 不算 LangGraph 工作流；V2 并行案例必须用 StateGraph |
| 版本号各报告略有出入 | 锁定目标：`langchain>=1.6,<2`、`langgraph>=1.3,<2`；案例内写可安装范围 |

## Wave 1 建设清单（第二轮并行，先补基础入口 + 关键缺口）

| 建设组 | 案例 ID（互不重叠文件） |
|---|---|
| A | `first-create-agent`, `weather-tool-agent`, `multi-tool-agent`, `agent-multi-turn-memory` |
| B | `basic-vector-rag`, `rag-answer-citations`, `bm25-keyword-hit`, `hybrid-bm25-vector-rrf` |
| C | `basic-pydantic-extract`, `classify-ticket-literal`, `summarize-fixed-bullets`, `load-pdf-pages-local` |
| D | `basic-linear-workflow`, `intent-conditional-router`, `graph-parallel-join`, `human-approve-action` |
| E | `sqlite-fixed-query`, `sqlite-order-tool`, `nl-filter-sql`, `describe-image-standard` |
| F | `init-chat-model-timeout`, `stream-chat-tokens-gather`, `model-fallback-on-timeout`, `trim-then-ask` |

Wave 2（审查后再建）：middleware HITL、supervisor 子 Agent、Send map-reduce、SQL Agent Chinook、增量索引、LangSmith dataset、OCR/DOCX 等。

## 去重原则

优先复用 Ops/V1 中已验证的完整思路，但代码必须在本仓库重写为独立可运行脚本，并统一接本地 Ollama；不得只复制 HTML 碎片页。
