# LangChain Gallery V2 — 交付报告

日期：2026-12-14

## 1. 网站访问

- 本地开发服务：http://127.0.0.1:4174/
- 启动：`npm run dev`（先构建 `bundle.json`）
- 源码：`/Volumes/个人资料/2026/开发项目/一次性应用/langchain-gallery-v2`

## 2. 项目结构

| 路径 | 内容 |
|---|---|
| `content/taxonomy.json` | 7 域分类（6 outcome + common） |
| `content/cases/` | 33 个案例元数据 |
| `examples/` | 完整可运行 Python |
| `fixtures/` | 样例数据 |
| `site/` | Vite 静态站 |
| `research/` | 六路调研 + 建设 VERIFY |
| `reports/` | 整合 / 审查 / 本交付报告 |

## 3. 最终任务分类

- **Agent 开发** — basic / dialogue / output / controlled / compose …
- **RAG 与知识库** — basic / retrieve / advanced …
- **文档处理与信息提取** — extract / classify / rewrite / loaders …
- **数据库查询与工具** — query / nl2sql …
- **工作流与任务编排** — basics / branch / parallel / loops / hitl …
- **多模态应用** — vision …
- **通用操作** — models / messages …

## 4. 案例清单（33，全部 local）

Wave1（24）：基础 Agent/工具/多轮、向量 RAG/引用/BM25/混合、提取与 PDF、线性工作流/路由/并行/HITL、SQLite/NL-SQL/图像、模型/流式/fallback/trim。

Wave2（9）：
- Agent：`agent-structured-ticket`、`agent-hitl-refund`、`agent-sqlite-orders`
- 工作流：`send-map-reduce`、`command-route-update`、`loop-until-pass`
- 数据/RAG/加载：`sql-agent-chinook`、`agentic-rag-retrieve-tool`、`load-csv-rows`

## 5. 多 Agent 并行执行

| 轮次 | 方式 | 结果 |
|---|---|---|
| 第一轮调研 | 同时启动 A–F 六个 background Task | 六份 `research/agent-*/REPORT.md` |
| 第二轮建设 | 同时启动 A–F 六个建设组 | 24 案 + VERIFY |
| 第三轮审查 | 独立审查 Agent（非作者） | P0=0，P1=5 → 主 Agent 已全部修复 |
| Wave2 | 同时启动 W2-A / W2-D / W2-BE | +9 案 |

## 6. 重要验证结果

- 默认模型：本机 Ollama `qwen3.5:9b-mlx`；视觉 `qwen3-vl:8b`；embed `bge-m3`
- 独立审查抽查 12/24 EXIT 0；P1 修复后 BM25/流式/混合 RRF 复跑 EXIT 0
- Wave2 SQL Agent / Agentic RAG / HITL middleware 等均有 VERIFY 实跑记录
- 汇总：`content/verification.json`

## 7. 尚未覆盖（有意留到后续）

见 `reports/ROUND3_REVIEW.md`：Deep Agents 长任务、supervisor handoff、Rerank/增量索引、OCR/DOCX、音频、LangSmith Dataset、`langgraph dev` 部署等。低价值或强依赖云账号项已标注原因，不假装穷尽。

## 8. 已知缺陷

- 本地思考模型流式仍可能产生大量空 chunk（已 `think=False` + 有效内容断言）
- 部分 Agent 案例对本地 9B 工具调用稳定性敏感，需保持 Ollama 可用
- 网站视觉仍偏运营版 Gallery 皮肤，未做大改版

## 9. 后续最值得改善的一项

优先补 **Agent × RAG 组合的独立进阶入口** 与 **Deep Agents / 子 Agent 委派** 完整案例，这两块调研缺口对「能不能真正复用」增益最大。
