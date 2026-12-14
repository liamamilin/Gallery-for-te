# LangChain Gallery V2 — 第一轮调研共享规范

主 Agent 制定。六个子 Agent 必须遵守，但调研内容各自独立，不得互相等待。

## 项目目标

将 LangChain Gallery 建成系统化、案例完整可运行的操作案例库（参考 R Graph Gallery）：
用户按「想完成的事情」找到案例 → 复制完整实现 → 本地运行 → 得到明确结果。

## 现有资产（只读参考，勿改）

| 路径 | 说明 |
|---|---|
| `/Volumes/个人资料/2026/开发项目/一次性应用/langchain-gallery/` | V1：42 案例，taxonomy 偏技术领域 |
| `/Volumes/个人资料/2026/开发项目/一次性应用/langchain-ops-gallery/` | Ops 版：更严的完整案例粒度，taxonomy 按 outcome + common |

**禁止**修改上述两目录。本轮只写到 `langchain-gallery-v2/research/<你的目录>/`。

## 目标版本口径（2026-12）

- Python `>=3.11`
- LangChain / LangGraph **1.x**（以当前 PyPI / 官方文档为准，写明你查到的版本）
- 优先 `langchain.agents.create_agent`、LangGraph `StateGraph`、现代 structured output / middleware API
- 标注过时 API（如旧 `AgentExecutor`、旧 LCEL 碎片若仍存在于教程中）

## 案例元数据草案（调研时按此字段想案例，不必写满 JSON）

```text
id, domain, group, level(basic|standard|advanced)
title（最终能实现什么）
goal / result（运行后得到什么）
setup: python, install[], env[], files[]
packages[], explain[], modify[], limits
refs[], tags[], kind, verification{status, note}, related[]
```

验证状态枚举：`local` | `external` | `mock` | `partial` | `unverified`

## 分类原则（候选，可建议调整）

**按目标成果**：Agent 开发 / RAG 与知识库 / 文档处理与信息提取 / 数据库查询与工具 / 工作流与任务编排 / 多模态应用 / 调研发现的新领域

**通用操作**（跨域复用，但必须是完整可运行操作，不是 API 碎片）：模型配置、Prompt/Message、Tool、Structured Output、Streaming、Memory、Checkpoint、Middleware、人工审批、并发、异常处理、评估与观测

## 调研强制交付物

每个子 Agent 在自己目录写出 **一个** Markdown 报告文件 `REPORT.md`，必须包含：

1. 调研范围
2. 具体任务清单（表格：任务 | 希望结果 | 关键组件 | 依赖 | 现有覆盖 | 建议案例 ID）
3. 分类建议（domain / group / level）
4. 重要官方来源（URL + 用途，至少 5 条，需实际查阅）
5. 典型完整案例候选（≥8，含基础入口；每个写清「完整到什么程度」）
6. 发现的缺口（相对现有两仓库 + 相对官方能力）
7. 版本及兼容性注意事项

## 质量要求

- 必须独立搜集资料（官方文档、cookbook、集成文档、示例仓库），不能只抄官方侧边栏目录。
- 案例候选必须是「一件具体事情的最小完整实现」，禁止碎片化 API 介绍条目。
- 基础入口必须优先：从零创建基本 Agent / 带工具 Agent / 多轮对话 / 基本 RAG / 基本工作流 / 基本结构化提取 / 基本数据库查询（与你负责域相关的项必须覆盖）。
- 标明哪些可本地无 Key 验证、哪些需真实 API。

## 各 Agent 工作目录

| Agent | 目录 |
|---|---|
| A Agent 开发 | `research/agent-a-agents/` |
| B RAG 与知识库 | `research/agent-b-rag/` |
| C 文档处理与信息提取 | `research/agent-c-extraction/` |
| D 工作流、状态与执行控制 | `research/agent-d-workflows/` |
| E 数据、工具与多模态 | `research/agent-e-data-multimodal/` |
| F 通用能力、质量与生态 | `research/agent-f-common-quality/` |
