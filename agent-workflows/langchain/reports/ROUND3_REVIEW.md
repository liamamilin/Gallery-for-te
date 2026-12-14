# Round 3 独立质量审查报告

- **审查日**：2026-12-14
- **审查角色**：独立质量审查 Agent（不沿用建设组自评）
- **范围**：`content/cases/*.json`（24）+ `examples/*.py` + `research/build-*/VERIFY.md` + `content/taxonomy.json` + `content/CASE_SPEC.md` + `content/LOCAL_MODEL.md` + `site/`
- **解释器**：`langchain-gallery-v2/.venv312/bin/python`
- **模型口径**：`content/LOCAL_MODEL.md`（Ollama `qwen3.5:9b-mlx` / embed `bge-m3`）

---

## 摘要

| 项 | 结论 |
|---|---|
| 总体 | **有条件通过**（Wave1 七大基础入口齐全；抽查实跑与 VERIFY 一致） |
| 案例数 | 24（全部 `verification.status=local`） |
| **P0** | **0** |
| **P1** | **5** |
| **P2** | **7** |
| 基础入口遗漏 | **无**（7/7 已覆盖） |
| 过时主推 API（AgentExecutor / 旧 create_react_agent / RunnableParallel 冒充图） | **未发现** |
| domain/group 与 taxonomy 不符 | **未发现** |
| 未经验证却标 local（抽查样本） | **未发现**（抽查 12/24 均 EXIT 0，输出与 VERIFY 对齐） |
| 网站空壳 | **否**（bundle 含 24 案且 code 与 examples 同源）；但首页把**空 group 标签**一并展示，易造成覆盖假象 |

---

## 基础入口覆盖表

| 基础入口 | 期望 | 案例 id | 证据 | 结论 |
|---|---|---|---|---|
| 从零 Agent | `create_agent` 无工具可跑 | `first-create-agent` | `examples/first_create_agent.py`；VERIFY A | ✅ |
| 带工具 Agent | 工具结果进入最终回答 | `weather-tool-agent` | `create_agent` + `get_weather`；VERIFY A | ✅ |
| 多轮记忆 | checkpointer + thread | `agent-multi-turn-memory` | `InMemorySaver`；VERIFY A | ✅ |
| 基本 RAG | 加载→切分→embed→检索→生成 | `basic-vector-rag` | fixtures Markdown + `InMemoryVectorStore`；VERIFY B | ✅ |
| 基本工作流 | StateGraph 线性流水线 | `basic-linear-workflow` | 三节点 `OK|#42|VIP`；VERIFY D | ✅ |
| 基本结构化提取 | Pydantic + structured output | `basic-pydantic-extract` | `with_structured_output`；VERIFY C；独立复跑 JSON 正确 | ✅ |
| 基本数据库查询 | 固定/参数化查库可观察结果 | `sqlite-fixed-query`（+ `sqlite-order-tool`） | 固定 SELECT / `@tool`；VERIFY E；独立复跑 | ✅ |

补充：多工具择一（`multi-tool-agent`）、条件路由、并行 join、HITL interrupt、NL 受控筛选、视觉描述、通用模型/流式/fallback/trim 均已有 Wave1 覆盖，但不计入上表「强制七入口」。

---

## 具体问题列表

### P1

| # | 严重度 | 案例 / 位置 | 证据 | 建议修复 |
|---|---|---|---|---|
| 1 | P1 | `site/src/main.js` 首页 domain 卡 | `renderHome` 中 `domain.groups.map` **无条件**渲染全部二级 group 文案（含 agents 的 collab/longrun、rag ops、extraction batch、data api、workflows loops/persistence、multimodal audio、common tools/quality/runtime 等 **0 案例**组）。用户会以为这些方向已有入口。 | 只展示「有案例的 group」，或显式标注「待建」；勿用空标签充覆盖。 |
| 2 | P1 | `bm25-keyword-hit`、`hybrid-bm25-vector-rrf` | 实跑出现：`DeprecationWarning: langchain-community is being sunset`（`BM25Retriever`）。功能可用，但与调研 C/E「community 日落、新案例慎用」冲突。 | 改为自封装 `rank_bm25` + `BaseRetriever`，或迁到维护中的独立包；`limits`/`kind` 写明迁移风险。 |
| 3 | P1 | 元数据布局 vs `CASE_SPEC.md` | SPEC 要求 `sources.json`、`verification.json`；仓库实为 `content/refs.json`，**无** `verification.json`（实跑分散在 6 份 VERIFY.md）。 | 补 `verification.json` 汇总，或修订 CASE_SPEC 与构建脚本口径一致；避免规范与仓库漂移。 |
| 4 | P1 | `site/src/main.js` `levelBadge` | `map` 仅有 `basic/variant/advanced`，Wave1 存在 `standard`（如 `graph-parallel-join`、`human-approve-action`、`nl-filter-sql`、`model-fallback-on-timeout`），UI 显示英文 raw `standard`。 | 增加 `standard → 标准`（或 taxonomy 统一 level 枚举）。 |
| 5 | P1 | `stream-chat-tokens-gather`（VERIFY F） | VERIFY 记录 `empty_chunks=7055` 仍标 `local`。独立抽查未重跑该例，但建设记录显示本地思考模型流式噪声极大；易误导「流式质量正常」。 | 脚本侧过滤空 chunk / 强制 `think:False` 并断言有效 token 占比；或在 `verification.note`/`limits` 显著警告，必要时降为 `partial`。 |

### P2

| # | 严重度 | 案例 / 位置 | 证据 | 建议修复 |
|---|---|---|---|---|
| 6 | P2 | `weather-tool-agent` ↔ `multi-tool-agent` | 天气工具文案与调用路径高度重复；后者几乎覆盖前者天气支路。 | Wave1 可保留递进；后续合并说明或让 weather 例更短并在 multi 的 `related`/`explain` 标明「上一课」。 |
| 7 | P2 | `basic-vector-rag` ↔ `rag-answer-citations` | 同为向量 RAG + 本地作答；后者多引用校验。语料/管线重叠。 | 保留递进即可；标题/goal 更强调「引用接地」差异，避免首页像两个「基本 RAG」。 |
| 8 | P2 | `sqlite-fixed-query` | `packages: []`，纯 `sqlite3`，几乎无 LangChain API。作为「数据域地基」合理，但挂在 LC Gallery 易显突兀。 | `limits`/`kind` 写明「LC 前序地基」；或最小接入 `SQLDatabase` 薄封装。 |
| 9 | P2 | `sqlite-order-tool` | 仅 `find_orders.invoke`，无 Agent 循环。可独立跑，非碎片 API 页，但「工具+数据」叙事偏薄。 | Wave2 用 `agent-sqlite-orders` 闭环；本例 `related` 指向未来 Agent 案。 |
| 10 | P2 | `content/refs.json` | 同时存在 `structured` 与 `structured-output` 指向同一 URL。 | 去重，案例 refs 统一键名。 |
| 11 | P2 | `site/package.json` | `"name": "langchain-ops-gallery-site"` 残留 Ops 命名。 | 改为 `langchain-gallery-v2-site`。 |
| 12 | P2 | `describe-image-standard` 等未抽查子集 | 本轮未独立复跑视觉 / 重 Agent（耗时长）。VERIFY E/A 有记录，**残留复验风险**。 | 主 Agent 补抽 `describe-image-standard`、`weather-tool-agent` 各 1 次记入 `verification.json`。 |

### 已排除（检查后无问题）

| 检查项 | 结论 |
|---|---|
| 碎片化「只有 API 介绍」 | 24 案均有可观察 stdout / 业务结果；无纯文档碎片页 |
| 隐性依赖其他案例 | 仅共享 `_gallery_runtime`（CASE/Brief 允许）；fixtures 按 case id 隔离；工具定义自包含 |
| 假冒 LangGraph 并行 | `graph-parallel-join` 为 `StateGraph` 多出边 + join；VERIFY D 明确禁止 RunnableParallel |
| Agent 过时工厂 | 四处 Agent 均 `langchain.agents.create_agent` |
| domain/group 非法 | 脚本校验 taxonomy：0 违规 |
| 网站无案例空壳 | `bundle.json` 24 案；抽查 3 例 code 与 `examples/` 字节级一致；case 页渲染 code/explain/setup |

---

## 抽查实跑结果表

环境：

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export OPENAI_EMBED_MODEL=bge-m3:latest
export OPENAI_BASE_URL=http://127.0.0.1:11434/v1
cd langchain-gallery-v2
```

| # | 案例 | 命令 | EXIT | 输出摘要（独立复跑） | 与 VERIFY 对比 | 结论 |
|---|---|---|---|---|---|---|
| 1 | `basic-linear-workflow` | `.venv312/bin/python examples/basic_linear_workflow.py` | 0 | `OK|#42|VIP` | 一致（D） | ✅ local 可信 |
| 2 | `sqlite-fixed-query` | …`sqlite_fixed_query.py` | 0 | `[('A17',)]` | 一致（E） | ✅ |
| 3 | `bm25-keyword-hit` | …`bm25_keyword_hit.py` | 0 | `ERR-4021 … Payment declined…` | 一致（B）；另见 community 警告 | ✅+P1 |
| 4 | `load-pdf-pages-local` | …`load_pdf_pages_local.py` | 0 | `pages=2` + 两页预览 | 一致（C） | ✅ |
| 5 | `graph-parallel-join` | …`graph_parallel_join.py` | 0 | `缺货；配送较慢` | 一致（D） | ✅ |
| 6 | `human-approve-action` | …`human_approve_action.py` | 0 | `paused_payload …` → `refunded:500` | 一致（D） | ✅ |
| 7 | `sqlite-order-tool` | …`sqlite_order_tool.py` | 0 | `[(1, 'coffee', 2)]` | 一致（E） | ✅ |
| 8 | `intent-conditional-router` | …`intent_conditional_router.py` | 0 | FAQ / TICKET 两行 | 一致（D） | ✅ |
| 9 | `init-chat-model-timeout` | …`init_chat_model_timeout.py` | 0 | 中文一句解释 SQLite | 语义一致（F；措辞非逐字） | ✅ |
| 10 | `basic-pydantic-extract` | …`basic_pydantic_extract.py` | 0 | `{"name":"林沫","email":"lin@example.com","phone":null}` | 一致（C） | ✅ |
| 11 | `nl-filter-sql` | …`nl_filter_sql.py` | 0 | `status=sent, rows=[('B23',)]` | 一致（E） | ✅ |
| 12 | `hybrid-bm25-vector-rrf` | …`hybrid_bm25_vector_rrf.py` | 0 | RRF top-1=`err-4021` | 一致（B）；community 警告 | ✅+P1 |

未抽查但仍标 local 的案例（依赖 VERIFY，建议 Wave 修补验）：`first-create-agent`、`weather-tool-agent`、`multi-tool-agent`、`agent-multi-turn-memory`、`basic-vector-rag`、`rag-answer-citations`、`classify-ticket-literal`、`summarize-fixed-bullets`、`describe-image-standard`、`model-fallback-on-timeout`、`stream-chat-tokens-gather`、`trim-then-ask`。

---

## 仍未覆盖的重要任务（相对六份 research/*/REPORT.md）

对照 Wave1 已建 24 案与 ROUND1「Wave2」清单，下列仍属调研报告中的高价值缺口（按域）：

### Agent A
- Agent 级 `response_format` / `structured_response`（`agent-structured-ticket`）
- `HumanInTheLoopMiddleware` 工具审批（`agent-hitl-refund`）— 现有仅为 workflows 裸 `interrupt`
- SummarizationMiddleware、角色 middleware
- supervisor / handoff / Deep Agents 长任务
- Agent + RAG 工具、Agent + SQLite 订单闭环

### RAG B
- 独立切分入口（recursive / markdown / token）
- Rerank、查询改写多路、MMR
- Agentic RAG（retrieve-as-tool）
- 增量索引 `RecordManager`
- grade → rewrite 循环

### Extraction C
- 嵌套订单行、map-merge 长摘要、分块批量抽取
- DOCX / CSV loader、PDF 表结构、OCR 扫描件
- `create_agent(response_format=…)` 提取路径
- 目录批量 + 失败隔离

### Workflows D
- `Send` map-reduce、Command 路由更新
- 循环质量门、节点 `RetryPolicy`、失败后续跑、time-travel
- SQLite/Postgres 持久化 checkpoint
- 工作流内嵌 `create_agent`、子图

### Data / Multimodal E
- 完整 SQL Agent（Chinook + list/schema/query）
- 只读护栏、HTTP/OpenAPI 工具、CSV 聚合与写报告
- 音频待办、视频摘要、MCP 桥、工具返回 image block
- 截图结构化抽字段（相对仅描述图）

### Common F
- 跨 provider 切换、`with_retry`、限流 + batch
- `usage_metadata` / 聚合回调、prompt cache
- LangSmith 追踪与 Dataset experiment
- Fake 模型 Agent 单测、pytest integration marker
- `langgraph dev` 本地 Agent Server

---

## 给主 Agent 的必修复清单（按优先级）

### 立即（P1，本轮应收口）

1. **首页空 group 假覆盖**：改 `site/src/main.js`，domain 卡只展示有案例的 group（或标「待建」）。
2. **BM25 community sunset**：`bm25-keyword-hit` / `hybrid-bm25-vector-rrf` 去掉对日落包的硬依赖，消除 DeprecationWarning。
3. **对齐 CASE_SPEC 元数据**：补 `content/verification.json`（汇总 24 案 EXIT/证据路径），并统一 `sources.json`↔`refs.json` 命名。
4. **UI `standard` 等级徽章**：`levelBadge` 支持 `standard`。
5. **流式空 chunk**：复核 `stream-chat-tokens-gather`；要么修脚本质量门槛，要么降级/加显著 limits。

### 尽快（P2）

6. 去重 `refs.json` 的 structured 双键；改 site package name。
7. 补抽验：`describe-image-standard` + 任一 Agent 工具例，写入 verification 汇总。
8. 文案区分 `basic-vector-rag` vs `rag-answer-citations`；`sqlite-fixed-query` 标明「LC 前序地基」。

### Wave2 内容（非本轮假通过条件，但是调研承诺）

9. 优先补：`agents/controlled`（HITL middleware）、`agents/output`（Agent structured）、`data` SQL Agent、`workflows` Send/loop、`common/quality` 离线评估。
10. 其次：Agent×RAG/DB compose、增量索引、音频、OCR/DOCX。

---

## 审查方法备注

- 未采信建设组「全部 local」口头结论；以独立 `.venv312` 实跑 + VERIFY 文本对照为准。
- taxonomy 用脚本校验 domain/group 合法性；bundle↔examples 抽查字节一致。
- 本 Agent **未大规模改代码**；修复交主 Agent 执行。
