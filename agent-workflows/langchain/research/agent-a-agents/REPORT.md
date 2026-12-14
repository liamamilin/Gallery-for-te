# Agent A — Agent 开发调研报告

> 调研日期：2026-12-14  
> 口径：Python `>=3.11`；LangChain / LangGraph **1.x**（PyPI 当日：`langchain==1.6.0`，`langgraph==1.3.3`，`deepagents==0.7.49`）  
> 只读对照：`langchain-gallery/`（V1）、`langchain-ops-gallery/`（Ops）  
> 规范：`research/SHARED_BRIEF.md`

---

## 1. 调研范围

本 Agent 覆盖「按目标成果」域中的 **Agent 开发**：从零创建基本 Agent，到工具循环、多轮记忆、结构化输出、中间件与人工审批，再到多 Agent / 子 Agent / Deep Agents 长任务，以及 Agent 与 RAG、数据库的组合。

| 子主题 | 调研重点 | 官方主入口 |
|---|---|---|
| 基础 Agent 创建（从零） | `langchain.agents.create_agent`；model / tools / system_prompt / invoke | [Agents](https://docs.langchain.com/oss/python/langchain/agents)、[Quickstart](https://docs.langchain.com/oss/python/langchain/quickstart) |
| 模型接入 | `provider:model` 字符串或 `init_chat_model` / Chat* 实例 | [What's new in v1](https://docs.langchain.com/oss/python/releases/langchain-v1)、Models |
| Tool 定义与调用 | 可调用 / `@tool` / provider tool dict；`ToolRuntime` | [Tools](https://docs.langchain.com/oss/python/langchain/tools) |
| 多工具 Agent | 多 tool schema 择一或并行 tool call | Agents + Tools |
| 多轮对话 | `checkpointer` + `thread_id` | [Short-term memory](https://docs.langchain.com/oss/python/langchain/short-term-memory) |
| Memory 与状态 | AgentState、自定义 `state_schema`、`context`、Store/长期记忆 | Short-term memory、Context engineering |
| Structured Output | `response_format` / `ToolStrategy` / `ProviderStrategy` → `structured_response` | [Structured output](https://docs.langchain.com/oss/python/langchain/structured-output) |
| Middleware | 预置 PII / Summarization / HITL / TodoList 等 + 自定义 hooks | [Middleware overview](https://docs.langchain.com/oss/python/langchain/middleware/overview)、built-in |
| 人工审批 | `HumanInTheLoopMiddleware`；对比裸 `interrupt` | [Human-in-the-loop](https://docs.langchain.com/oss/python/langchain/human-in-the-loop) |
| 多 Agent 协作 | supervisor-as-tools；handoffs + `Command` | [Multi-agent subagents](https://docs.langchain.com/oss/python/langchain/multi-agent/subagents)、[Handoffs](https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs) |
| 子 Agent 委派 | Deep Agents `subagents=` / `task()`；isolated vs fork | [Deep Agents subagents](https://docs.langchain.com/oss/python/deepagents/subagents) |
| 长任务执行 | `create_deep_agent`：规划、文件系统、摘要、子 Agent | [Deep Agents overview](https://docs.langchain.com/oss/python/deepagents/overview) |
| Agent × RAG / DB | 检索工具 + SQL/只读查询工具挂进 `create_agent` | Agents + Tools + RAG/SQL 集成文档 |

**刻意不收进「碎片 API 页」的内容**：单独的 `AgentExecutor`、旧 LCEL 拼装教程、无 invoke 结果的 `@tool` 定义页、纯 `stream()` 一行示例。

---

## 2. 具体任务清单

| 任务 | 希望结果 | 关键组件 | 依赖 | 现有覆盖 | 建议案例 ID |
|---|---|---|---|---|---|
| 从零创建无工具问候 Agent | 终端打印一句完整中文问候 | `create_agent` + model 字符串 | API Key | **缺口**：Ops 从天气工具起步；V1 有 `configure-model` 但非 Agent | `first-create-agent` |
| 创建会调本地天气工具的 Agent | 问城市天气 → 工具结果写入最终回答 | `create_agent` + 函数/`@tool` | API Key | Ops `weather-tool-agent`；V1 `order-tool-agent`（订单） | `weather-tool-agent`（复用/对齐） |
| 用 `init_chat_model` / `provider:model` 接入模型 | 同一 Agent 可换 provider 字符串跑通 | `create_agent(model=...)` | API Key | Ops `first-chat-model`（非 Agent）；V1 `configure-model` | `agent-model-string` |
| 定义带 schema 的工具并被 Agent 调用 | 非法参数被拦；合法调用返回业务字符串 | `@tool` + Pydantic / 类型注解 | 可 local 测工具；Agent 需 Key | Ops `validated-pricing-tool`（无 Agent）；V1 `define-tool` | `agent-validated-tool` |
| 多工具按意图择一 | 问天气走 weather、问订单走 order | `tools=[...]` | API Key | Ops `multi-tool-agent` | `multi-tool-agent`（复用） |
| 同一 thread 多轮记住名字 | 第二轮回复含第一轮登记名 | `create_agent` + `InMemorySaver` + `thread_id` | API Key（官方路径）；mock 可 local | Ops/V1 多为 **裸 StateGraph mock**，非 `create_agent` | `agent-multi-turn-memory` |
| Agent 返回结构化业务对象 | `result["structured_response"]` 为 Pydantic 实例 | `response_format` / `ToolStrategy` | API Key | 仅有模型级 extract/classify，**无 Agent 级** | `agent-structured-ticket` |
| 敏感工具调用前人工批准 | 中断 → approve/reject → 最终状态 | `HumanInTheLoopMiddleware` + checkpointer | 可 mock 决策路径；真模型需 Key | Ops/V1 仅裸 `interrupt`，**无 HITL middleware** | `agent-hitl-refund` |
| 长对话自动摘要再继续 | 超 token 后仍能答近轮问题 | `SummarizationMiddleware` | API Key | **缺口** | `agent-summarize-history` |
| 主 Agent 委派研究员子 Agent | 主 Agent 只见最终摘要，不见中间工具洪水 | `create_agent` + `@tool` 包装子 Agent **或** Deep Agents `subagents` | API Key | **缺口**（两仓库均无） | `supervisor-research-subagent` |
| 用 Deep Agents 生成多节周报 | 周报含数据节与行动节 | `create_deep_agent` + 本地 metrics 工具 | API Key + `deepagents` | V1 `deep-agent-report`；Ops 明确未收 | `deep-agent-weekly-report` |
| Agent 挂 BM25/向量检索工具做 RAG 问答 | 答案含可校验 source id | `create_agent` + retriever `@tool` | API Key（或 mock 检索） | Ops/V1 有 RAG **链**，无 **Agent+检索工具** 闭环 | `agent-rag-policy-qa` |
| Agent 挂 SQLite 只读订单工具 | 自然语言问订单 → 工具查库 → 中文答复 | `create_agent` + sqlite `@tool` | API Key；库可 local | Ops `sqlite-order-tool`（无 Agent）；V1 `order-tool-agent`（内存 dict）/ `natural-language-sql`（非 Agent 循环） | `agent-sqlite-orders` |
| 自定义 middleware 改写 system / 限工具 | 按 `context.user_role` 切换工具集 | `AgentMiddleware.wrap_model_call` + `context_schema` | API Key | **缺口** | `agent-role-middleware` |
| 客服 handoff 转到退款专员 | 状态 `active_agent` 切换后由专员对话 | handoff `Command` / 多节点图 | API Key 或 mock 路由 | **缺口** | `agent-handoff-refund` |

任务行数：**15**（≥12）。

---

## 3. 分类建议（domain / group / level）

建议在 Ops 的 `agents` outcome 域上扩展 group，使「从零入口」与「协作 / 长任务」可见，避免全部塞进 `basic`。

### 推荐 domain：`agents`（目标成果）

| group | 中文 | level 建议 | 案例类型 |
|---|---|---|---|
| `basic` | 基础 Agent | basic → standard | 从零 `create_agent`、单工具、多工具、模型字符串接入 |
| `dialogue` | 对话与记忆 | basic → advanced | 多轮 checkpointer、摘要中间件、自定义 state / context |
| `output` | 结构化与输出控制 | basic → standard | Agent `response_format`、流式 structured（可与 common 交叉引用） |
| `controlled` | 受控执行 | basic → advanced | HITL middleware、PII、工具错误中间件、角色限权 |
| `collab` | 多 Agent 与委派 | standard → advanced | supervisor-as-tools、handoffs、Deep Agents subagents |
| `longrun` | 长任务 | advanced | `create_deep_agent`、规划/文件系统/todo |
| `compose` | 与知识库/数据组合 | standard → advanced | Agent+RAG 工具、Agent+SQLite |

### 与 common 的边界

| 放在 `agents` | 放在 `common`（可 related 互链） |
|---|---|
| 「做完一件带工具循环的事」 | 纯模型调用、纯 `@tool` 校验、纯 trim_messages、纯 fallback |
| HITL **挂在 Agent 工具策略上** | 裸 `interrupt` 图教学（工作流域也可收） |
| Agent 级 structured_response | 模型 `with_structured_output` 单次提取 |

### level 约定

- **basic**：复制即跑，≤1 个外部概念（工具或 checkpointer 二选一优先）。
- **standard**：2–3 个概念组合（多工具 + 记忆，或 Agent + DB）。
- **advanced**：中间件组合、多 Agent、Deep Agents、生产级 checkpointer。

---

## 4. 重要官方来源

以下 URL **均已实际打开阅读**（非仅侧边栏罗列）：

| URL | 用途 |
|---|---|
| https://docs.langchain.com/oss/python/langchain/agents | `create_agent` 核心：model/tools/system_prompt/state/checkpointer/middleware 入口 |
| https://docs.langchain.com/oss/python/langchain/quickstart | 官方「几分钟第一个 Agent」路径；安装与 API Key 约定 |
| https://docs.langchain.com/oss/python/releases/langchain-v1 | v1 标准：`create_agent` 取代 `create_react_agent`；预置 middleware 与 structured 主循环 |
| https://docs.langchain.com/oss/python/migrate/langchain-v1 | 过时 API 对照：`prompt`→`system_prompt`、hooks→middleware、`AgentExecutor`/`langchain-classic` |
| https://docs.langchain.com/oss/python/langchain/tools | 工具定义、`ToolRuntime`、state/context 注入 |
| https://docs.langchain.com/oss/python/langchain/short-term-memory | `InMemorySaver` / Postgres checkpointer + `thread_id` 多轮 |
| https://docs.langchain.com/oss/python/langchain/structured-output | Agent `response_format`、`ToolStrategy`/`ProviderStrategy`、`structured_response` |
| https://docs.langchain.com/oss/python/langchain/human-in-the-loop | `HumanInTheLoopMiddleware`：approve/edit/reject/respond；batched vs per-call |
| https://docs.langchain.com/oss/python/langchain/multi-agent/subagents | supervisor 把子 Agent 当 tool；与 router 区别 |
| https://docs.langchain.com/oss/python/deepagents/overview | `create_deep_agent` 长任务 harness |
| https://docs.langchain.com/oss/python/deepagents/subagents | Deep Agents 子 Agent 字段、`isolated`/`fork`、默认 `general-purpose` |

补充（迁移警示）：https://docs.langchain.com/oss/python/migrate/langgraph-supervisor — `langgraph-supervisor` 不再积极维护，应改为 `create_agent` + tool 委派。

---

## 5. 典型完整案例候选（≥8，含基础入口）

每个候选均为「一件具体事情的最小完整实现」；注明完整度与验证方式。

### 5.1 `first-create-agent`（基础入口 · 必须优先）

- **title**：从零创建一个会打招呼的 Agent  
- **goal**：`create_agent(model="openai:gpt-4o-mini", tools=[], system_prompt=...)` → `invoke` → 打印最终 AI 文本  
- **完整到**：安装说明 + env + 单文件 + 可观察输出；**不**引入工具/图概念  
- **verification**：`external`（需 API）；可用假模型做 `mock` 变体教 invoke 形状  
- **现有**：两仓库均无「无工具从零 Agent」独立案例  

### 5.2 `weather-tool-agent`（基础 · 单工具）

- **title**：创建能查询天气的 Agent  
- **goal**：用户问城市 → 调用本地 `get_weather` → 最终回答含工具事实  
- **完整到**：工具定义 + `create_agent` + invoke + 打印最后一条消息（对齐 Ops 已有粒度）  
- **verification**：`external`  
- **现有**：Ops 已有；V1 近似为 `order-tool-agent`  

### 5.3 `multi-tool-agent`（基础变体 · 多工具）

- **title**：同一 Agent 按问题选择天气或订单工具  
- **完整到**：≥2 tools + 两则用户问题演示择一  
- **verification**：`external`  
- **现有**：Ops 已有  

### 5.4 `agent-multi-turn-memory`（对话）

- **title**：用 checkpointer 在同一 thread 记住用户名字  
- **goal**：两轮 `invoke` 共用 `thread_id`；第二轮叫出名字  
- **完整到**：`create_agent(..., checkpointer=InMemorySaver())` + config；对比错误 thread 无记忆  
- **verification**：`external`（真模型）；另可提供 `local` mock 节点对照教学  
- **现有**：Ops `multi-turn-thread` / V1 `conversation-thread` 是裸图，**未绑 create_agent**  

### 5.5 `agent-structured-ticket`（Structured Output）

- **title**：客服 Agent 工具查单后返回结构化工单对象  
- **goal**：`response_format=TicketResult` → `structured_response` 含 status/order_id  
- **完整到**：Pydantic schema + 一工具 + 打印 `repr(structured_response)`  
- **verification**：`external`  
- **现有**：缺口  

### 5.6 `agent-hitl-refund`（人工审批）

- **title**：退款工具调用前用 HITL 中间件等待批准  
- **goal**：模型提出 `refund` → 中断 → `Command(resume=approve)` → 执行并打印结果  
- **完整到**：`HumanInTheLoopMiddleware(interrupt_on={"refund": ...})` + checkpointer；与裸 `interrupt` 案例互链  
- **verification**：`external` 或 `partial`（中断协议可用 mock 工具演示形状）  
- **现有**：仅有裸 interrupt（Ops `human-approve-refund`、V1 `approve-draft`）  

### 5.7 `supervisor-research-subagent`（多 Agent / 委派）

- **title**：主编排 Agent 委派「研究员」子 Agent 汇总政策要点  
- **goal**：主 Agent 调 `research_expert` tool → 子 Agent 多步工具 → 主 Agent 只输出最终三点摘要  
- **完整到**：两个 `create_agent` + tool 包装；断言主对话消息数远少于子内部步数（可用计数打印）  
- **verification**：`external`  
- **现有**：缺口；Deep Agents 路径可作为 advanced 变体 `deep-subagent-delegate`  

### 5.8 `deep-agent-weekly-report`（长任务）

- **title**：用 Deep Agents 整理售后周报草稿  
- **goal**：`create_deep_agent` + 本地 metrics 工具 → 多节中文周报  
- **完整到**：单文件可跑；注明 recursion_limit；输出人工确认  
- **verification**：`external`  
- **现有**：V1 `deep-agent-report`；Ops 列为已知缺口  

### 5.9 `agent-rag-policy-qa`（Agent × RAG）

- **title**：政策问答 Agent：检索工具 + 带引用回答  
- **goal**：BM25/内存向量 `@tool` → Agent 作答 → 打印答案与合法 source id  
- **完整到**：本地语料文件 + 检索工具 + Agent；引用校验可复用 Ops grounding 思路  
- **verification**：检索部分 `local`；完整 Agent `external` → 标 `partial`/`external`  
- **现有**：RAG 链有，Agent 组合无  

### 5.10 `agent-sqlite-orders`（Agent × DB）

- **title**：自然语言问订单，Agent 调 SQLite 只读工具作答  
- **goal**：种子库 + `@tool` 参数化查询 + `create_agent` → 打印中文结论与命中行  
- **完整到**：`.db` 或启动时建表；禁止字符串拼接 SQL  
- **verification**：库 `local`；Agent `external`  
- **现有**：碎片齐全，缺「Agent 闭环」整页  

---

## 6. 发现的缺口

### 相对现有两仓库

| 缺口 | 说明 | 优先级 |
|---|---|---|
| **从零无工具 `create_agent` 入口** | Ops 以天气工具为第一 Agent；V1 无独立「Hello Agent」 | **P0** |
| **`create_agent` + checkpointer 多轮** | 现有多轮是裸 StateGraph mock，与官方 Quickstart/Short-term memory 不一致 | **P0** |
| **Agent 级 Structured Output** | 仅有模型级 extract/classify，无 `response_format`/`structured_response` | **P0** |
| **Middleware 全家桶** | Ops RESEARCH 已自陈；无 PII / Summarization / HITL middleware / 自定义 middleware | **P0** |
| **HumanInTheLoopMiddleware** | 仅有图级 `interrupt`，缺官方推荐的 Agent 工具审批路径 | **P0** |
| **多 Agent / 子 Agent** | 两仓库均无 supervisor-as-tools、handoffs、Deep Agents subagents | **P1** |
| **Deep Agents 深度** | V1 仅最小周报；缺 subagents、memory 文件、skills | **P1** |
| **Agent+RAG / Agent+SQL 闭环** | 检索与 SQL 案例在，但未挂进 Agent 工具循环 | **P1** |
| **ToolRuntime / context_schema** | 工具读 state、按用户上下文限权未成案例 | **P2** |
| **过时 API 警示页** | 仓库示例已多用 `create_agent`，但需在文案标明勿用 `AgentExecutor` / `create_react_agent` / `langgraph-supervisor` | **P2** |

### 相对官方能力（2026-12 文档）

- 官方把 **middleware** 定义为 `create_agent` 的一等扩展面；Gallery 几乎空白。  
- 官方多 Agent 文档已转向 **tool 委派**，并弃用 `langgraph-supervisor` 积极维护路径。  
- Deep Agents 提供规划、虚拟文件系统、子 Agent、长期 memory 文件；Gallery 仅触及 `create_deep_agent` 最小调用。  
- HITL 决策类型含 approve / edit / reject / respond，且存在 batched → per-call 默认演进；现有案例未覆盖。

### 覆盖矩阵（摘要）

| 主题 | V1 | Ops | V2 建议 |
|---|---|---|---|
| 从零 Agent | 弱 | 弱（跳过无工具） | 新建 `first-create-agent` |
| 单/多工具 | 有 | 有 | 对齐复用 |
| 多轮记忆（Agent） | mock 图 | mock 图 | 新建 create_agent 版 |
| Structured（Agent） | 无 | 无 | 新建 |
| Middleware / HITL middleware | 无 | 无 | 新建 |
| 多 Agent / 子 Agent | 无 | 无 | 新建 |
| Deep Agents | 最小 | 无 | 升级 + Ops 补收 |
| Agent+RAG/DB | 碎片 | 碎片 | 组合案例 |

---

## 7. 版本及兼容性注意事项

### 锁定建议（调研当日 PyPI）

| 包 | 观测版本 | 建议约束 |
|---|---|---|
| `langchain` | 1.6.0 | `langchain>=1.4,<2`（HITL per-call 需 `>=1.4.6`；HITL 元数据标记需 `>=1.5.2`） |
| `langgraph` | 1.3.3 | `langgraph>=1,<2` |
| `deepagents` | 0.7.49 | `deepagents>=0.3,<1`（API 仍快变，案例需钉小版本测） |
| Python | — | `>=3.11`（与 SHARED_BRIEF 一致；langchain 1.5+ / core 1.8+ 已抬最低版本） |

### 必须采用的现代 API

- `from langchain.agents import create_agent`  
- `system_prompt=`（不是旧 `prompt=`）  
- 短期记忆：`checkpointer=` + `config={"configurable": {"thread_id": ...}}`  
- 结构化：`response_format=` → 读 `structured_response`  
- 审批：优先 `HumanInTheLoopMiddleware`；图教学可保留裸 `interrupt`  

### 标注为过时 / 勿作为新案例主路径

| 过时项 | 替代 |
|---|---|
| `langchain.agents.AgentExecutor` / 旧 agent 类型 | `create_agent` |
| `langgraph.prebuilt.create_react_agent` | `langchain.agents.create_agent` |
| `langgraph-supervisor.create_supervisor`（积极维护停止） | 子 Agent 包装为 `@tool` |
| 预绑定 tools 的 model 传入 `create_agent`（migration 标明不支持） | 把 tools 交给 `create_agent`；动态选用 middleware |
| `langchain-classic` 中的旧 chain/retriever 作为 Agent 主教程 | 仅作兼容说明 |

### 验证策略建议

| 类型 | 适用 |
|---|---|
| `local` | 裸 interrupt、SQLite 建库、BM25 检索工具单测、middleware 单元形状（无 LLM） |
| `external` | 一切真实 tool-calling / structured_response / Deep Agents |
| `mock` | 教学 invoke/state 形状、CI 无 Key |
| `partial` | Agent+RAG：检索 local + 生成 external |

### 文案与实现陷阱

1. **MemorySaver vs InMemorySaver**：新旧文档混用；新案例统一跟当前 docs（`InMemorySaver`）。  
2. **Ops 多轮案例无 API**：适合 `local`，但不能替代「官方 create_agent 多轮」页。  
3. **Deep Agents 默认带文件系统/子 Agent**：案例需写清「最小工具集」与「关掉/覆盖默认」方式，避免输出不可控。  
4. **模型名**：文档示例模型 ID 更新快；案例用环境变量 `OPENAI_MODEL` / `provider:model` 字符串，避免写死过期 slug。

---

## 附录 A — 对照索引（现有相关案例）

| ID | 仓库 | 与本域关系 |
|---|---|---|
| `weather-tool-agent` / `multi-tool-agent` | Ops | 可直接升为 V2 basic |
| `multi-turn-thread` / `human-approve-refund` | Ops | 保留为图教学；另建 create_agent 版 |
| `order-tool-agent` / `deep-agent-report` | V1 | 对齐 API 后迁入 |
| `define-tool` / `tool-binding` / `validated-pricing-tool` | 两仓 | common；Agent 案例 related |
| `sqlite-order-tool` / `natural-language-sql` | 两仓 | 组合成 `agent-sqlite-orders` |
| `markdown-rag-citations` / `rag-citations` | 两仓 | 组合成 `agent-rag-policy-qa` |

## 附录 B — 建议落地优先级（给主 Agent）

1. P0 基础入口：`first-create-agent` → `weather-tool-agent` → `multi-tool-agent`  
2. P0 官方对齐：`agent-multi-turn-memory`、`agent-structured-ticket`、`agent-hitl-refund`  
3. P1 组合与协作：`agent-sqlite-orders`、`agent-rag-policy-qa`、`supervisor-research-subagent`、`deep-agent-weekly-report`  
4. P2 深化：`agent-summarize-history`、`agent-role-middleware`、`agent-handoff-refund`
