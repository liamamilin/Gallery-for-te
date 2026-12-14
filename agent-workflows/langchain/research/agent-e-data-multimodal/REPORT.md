# Agent E 调研报告：数据、工具与多模态

调研日期：2026-12-14  
版本口径（实测 PyPI）：`langchain==1.4.10`，`langgraph==1.2.25`，`langchain-community==0.4.2`  
目标栈：Python `>=3.11`，LangChain / LangGraph **1.x**，优先 `langchain.agents.create_agent` + `@tool` / `SQLDatabaseToolkit.get_tools()`，标准多模态 content blocks。

---

## 1. 调研范围

本 Agent 覆盖「用户要把外部世界的数据拿进来 / 写出去 / 让模型看懂非文本」的完整操作案例：

| 子域 | 具体能力 | 本轮是否必须产出基础入口 |
|---|---|---|
| SQL 数据库查询 | 固定 SQL、`SQLDatabase`、只读参数化查询工具 | **是**（基本数据库查询） |
| 自然语言 → SQL | 受控结构化筛选；自由 SQL Agent（list/schema/query 循环） | **是**（NL→SQL 完整 Agent） |
| 外部 API | HTTP GET/POST 封装为工具；OpenAPI / RequestsToolkit；本地 mock server | 是 |
| 工具封装 | `@tool`、Pydantic `args_schema`、多工具 Agent、工具返回多模态块 | 是（与 Agent A/F 交叉，本域偏「接数据」） |
| 数据查询与转换 | CSV/JSON → 聚合报告；pandas 只读分析工具（避免 experimental REPL Agent） | 是 |
| 图像理解 | URL / base64 / 标准 `{"type":"image"}` 块；截图抽字段；alt 文案 | 是 |
| 音频处理 | 音频 content block 提取待办；专用转录端点说明 | 是 |
| 视频及其他多模态 | video content block；工具返回 image 块 | 是（可 advanced） |
| 文件生成 | Agent/工具写出 CSV / Markdown 报告文件 | 是 |
| 结构化数据处理 | JSON 规范化、表格式结果 → Pydantic / DataFrame | 是 |

**只读对照资产**

- `langchain-gallery/`（V1）：`fixed-sql-report`、`natural-language-sql`、`define-tool`、`order-tool-agent`、`mcp-stdio`、`photo-alt-text`、`screenshot-fields`、`audio-action-items`
- `langchain-ops-gallery/`：`sqlite-order-tool`、`validated-pricing-tool`、`weather-tool-agent`、`multi-tool-agent`、`describe-image-url`；明确缺口含 **NL→SQL Agent、音频**

**调研方法**：官方 SQL Agent / Tools / Messages / MCP 文档；community SQLDatabaseToolkit / RequestsToolkit；langchain-community sunset 议题；对照两仓库 taxonomy 与案例元数据。未改动只读仓库。

---

## 2. 具体任务清单

| 任务 | 希望结果 | 关键组件 | 依赖 | 现有覆盖 | 建议案例 ID |
|---|---|---|---|---|---|
| 用固定 SQL 从 SQLite 查出待发货订单 | 终端打印匹配行元组 | `sqlite3` / `SQLDatabase` + 预定义查询 | 无 Key | V1 `fixed-sql-report`（local）；Ops 无等价「纯 DB」入口 | `sqlite-fixed-query` |
| 把订单查询封成 `@tool`（参数化，禁止拼接） | `invoke({"sku":...})` 返回行 | `@tool` + `sqlite3` | 无 Key | Ops `sqlite-order-tool`；V1 部分在 agent 案例里 | `sqlite-order-tool` |
| 自然语言 → 受控筛选条件 → 参数化 SQL | 问「已发货订单」得到真实行 | structured output + SQL | API Key | V1 `natural-language-sql`；Ops **缺失** | `nl-filter-sql` |
| 构建完整 SQL Agent（列表明细→schema→执行→纠错） | 对 Chinook/样库问「某艺术家专辑数」得答案 | `create_agent` + list/schema/query tools 或 `SQLDatabaseToolkit` | API Key + 样库 | **两仓库均无**（Ops RESEARCH 明示缺口） | `sql-agent-chinook` |
| 只读护栏：禁止 DML、限制表、LIMIT | 尝试 DROP/UPDATE 被拒或失败信息清晰 | system prompt + 只读连接 + 表白名单 | 样库；Key 可选 | **无独立案例** | `sql-readonly-guard` |
| 封装外部 REST API 为工具并给 Agent 调用 | Agent 用 GET 取 JSON 并回答 | `@tool` + `httpx`/`requests` 或 RequestsToolkit | 网络；Key；可用 mock | **无**（仅 MCP/假天气） | `http-json-api-tool` |
| 带 Pydantic 校验的业务工具 | 合法算总额、非法被拦 | `@tool(args_schema=...)` | 无 Key | Ops `validated-pricing-tool`；V1 `define-tool` | `validated-pricing-tool` |
| 多工具 Agent 择一查天气或订单 | 按问题调用正确工具并打印最终回答 | `create_agent` + 多 tool | API Key | Ops `multi-tool-agent`；V1 `order-tool-agent` | `multi-tool-data-agent` |
| CSV/JSON 文件 → 聚合指标（工具内 pandas） | 打印汇总 dict / 写出 summary.json | `@tool` + pandas | 无 Key（样例文件） | **无** | `csv-aggregate-tool` |
| Agent/工具生成可下载 CSV 报告 | 工作目录出现 `report.csv` 且行数正确 | 文件写工具 + 可选 Agent | 无 Key 或 Key | **无** | `write-csv-report` |
| 用标准 content blocks 描述公网图片 | 一句中文描述 | `HumanMessage(content_blocks=[{"type":"image",...}])` | API Key | Ops `describe-image-url`（**旧** `image_url` 形态）；V1 `photo-alt-text` | `describe-image-standard` |
| 截图/商品图抽结构化字段或 alt | JSON 字段或短 alt | vision + structured output | API Key | V1 `screenshot-fields` / `photo-alt-text`；Ops 无抽字段 | `screenshot-extract-fields` |
| 短 WAV 音频提取待办列表 | 打印待办 bullet | audio content block | API Key + 音频模型 | V1 `audio-action-items`；Ops **未收录** | `audio-action-items` |
| 视频片段内容摘要（或说明 provider 限制） | 短摘要或明确跳过原因 | `{"type":"video",...}` + Gemini/支持方 | API Key + 短样片 | **无** | `video-clip-summarize` |
| 工具返回多模态结果（截图 image 块） | ToolMessage 含 image block，模型据此描述 | `@tool` 返回 content blocks | API Key；模型需支持 | **无**（官方 Tools 文档有模式） | `tool-return-image-block` |
| 本地 MCP stdio / 新 `MCPAdapter` 拉工具 | 调用远程工具拿价格等 | `langchain.mcp.MCPAdapter` 或 `langchain-mcp-adapters` | 无 Key（本地 server） | V1 `mcp-stdio`（旧 adapters）；Ops 未收录 | `mcp-tool-bridge` |

任务行数：16（≥12）。

---

## 3. 分类建议（domain / group / level）

建议 V2 延续 Ops 的 **outcome 优先**，本域拆成两个 outcome domain + 少量 common 交叉：

### Domain：`data`（数据库查询与工具）

| group | 含义 | 建议 level |
|---|---|---|
| `query` | 固定 SQL / 参数化工具 / 只读护栏 | basic → standard |
| `nl-sql` | 受控 NL→筛选；完整 SQL Agent | standard → advanced |
| `api` | 外部 HTTP / OpenAPI / mock API | standard |
| `transform` | CSV/JSON 聚合、文件写出、结构化转换 | basic → standard |
| `mcp` | MCP 工具桥接（可与 tools common 交叉） | standard |

### Domain：`multimodal`（多模态应用）

| group | 含义 | 建议 level |
|---|---|---|
| `vision` | 图像描述、截图抽字段、alt | basic → standard |
| `audio` | 音频 content block / 待办 | standard |
| `video` | 视频理解 | advanced |
| `tool-media` | 工具返回多模态块 | advanced |

### 与 common 的边界

- 「如何 `@tool` / 校验 schema」→ common `tools`（Ops 已有）。
- 「查真实 SQLite / 调真实 HTTP / 生成文件」→ **本域 outcome**，必须带可观察业务结果。
- 「仅 `bind_tools` 碎片」禁止单独成案例。

### Taxonomy 调整建议

1. Ops `data` 目前只有 `query` 一组，建议扩 `nl-sql`、`api`、`transform`。
2. Ops `multimodal` 仅 `vision`，建议补 `audio`（V1 已有用户需求）、可选 `video`。
3. V1 将 MCP 放在 `tools/mcp` 合理；V2 可保留在 `data/mcp` 或 common，但案例必须「调通一个工具拿回数」，不是适配器 API 介绍。

---

## 4. 重要官方来源

| URL | 用途（已实际查阅） |
|---|---|
| https://docs.langchain.com/oss/python/langchain/sql-agent | **现行** SQL Agent 教程：手写 `@tool` list/schema/query + `create_agent`；强调只读权限与纠错循环；**非** legacy `create_sql_agent` |
| https://docs.langchain.com/oss/python/langchain/tools | 工具定义、Agent/ToolNode 执行、**工具返回多模态 content blocks** |
| https://docs.langchain.com/oss/python/langchain/messages | 标准 multimodal blocks：`image` / `audio` / `video`（url、base64、file_id）；与 provider-native `image_url` 对照 |
| https://docs.langchain.com/oss/python/langchain/models | Tool calling 循环；多模态输入输出能力说明 |
| https://docs.langchain.com/oss/python/langchain/mcp | `MCPAdapter`（`langchain[mcp]>=1.4`，beta）替换旧 adapters 路径 |
| https://docs.langchain.com/oss/python/migrate/langchain-v1 | v1 标准 content blocks；`create_agent` 取代旧 agent 工厂 |
| https://reference.langchain.com/python/langchain_community （RequestsToolkit / SQL toolkit 条目） | community 内 HTTP / SQL toolkit 仍可用但包在 sunset 轨道 |
| https://github.com/langchain-ai/langchain-community/issues/674 | `langchain-community` sunset：新集成应独立包或自研薄封装，案例需标注迁移风险 |

补充（community / 生态，选型时注意过时）：

- SQLDatabaseToolkit 集成页（镜像站仍索引）：`SQLDatabaseToolkit(db, llm).get_tools()` + `create_agent`。
- `create_sql_agent` → 返回 **legacy `AgentExecutor`**，官方警告勿作新生产基础；Gallery **不得**作为推荐主路径。
- `langchain_experimental` 的 `create_csv_agent` / pandas agent：依赖 `PythonAstREPLTool` + 旧 `AgentExecutor`，**安全风险高**，V2 应用「受控 `@tool` + pandas」替代，而非收录 experimental agent。

---

## 5. 典型完整案例候选（≥8）

每个候选均为「一件具体事情的最小完整实现」；写明完整度与验证方式。

### 5.1 `sqlite-fixed-query`（basic，**基础入口：基本数据库查询**）

- **title**：查出 SQLite 中待发货订单并打印结果  
- **goal/result**：内存或文件库插入样例 → 执行固定 `SELECT` → stdout 可见 `('A17',)` 类结果  
- **完整到**：建库 + 插入 + 查询 + 打印；**不含** LLM  
- **verification**：`local`  
- **对照**：升级 V1 `fixed-sql-report`；Ops 缺「无 Agent 的纯查询」入口  

### 5.2 `sqlite-order-tool`（basic）

- **title**：用参数化工具按 SKU 查订单行  
- **goal/result**：`find_orders.invoke({"sku":"coffee"})` 返回行列表  
- **完整到**：建表 + `@tool` + 参数绑定（禁止 f-string SQL）+ 打印  
- **verification**：`local`  
- **对照**：直接复用/润色 Ops 同名案例  

### 5.3 `nl-filter-sql`（standard）

- **title**：用自然语言选出「已发货」订单（受控条件，非自由 SQL）  
- **goal/result**：模型输出封闭枚举筛选条件 → 参数化 SQL → 真实行  
- **完整到**：schema（Pydantic）+ LLM structured output + SQL 执行 + 打印  
- **verification**：`external`  
- **对照**：V1 `natural-language-sql`；比自由 SQL Agent 更适合作为安全默认  

### 5.4 `sql-agent-chinook`（advanced，**基础入口：完整 NL→SQL Agent**）

- **title**：对样例曲库用自然语言回答聚合问题  
- **goal/result**：例如「AC/DC 有多少张专辑？」→ Agent 经 list/schema/query 得到数字答案  
- **完整到**：样库准备（Chinook 下载或内置最小 schema）+ 3–4 个 SQL tools + `create_agent` + system prompt（禁 DML、LIMIT）+ 一次 `invoke` 打印最终消息  
- **verification**：`external`（需 Key；样库可 `local` 准备）  
- **完整度边界**：不接 HITL、不做多 DB；可选第二案例加人工批准执行 SQL  
- **API 选择**：优先官方教程手写 `@tool`（少 community 依赖）；或 `SQLDatabaseToolkit.get_tools()` 并标注 community sunset  

### 5.5 `http-json-api-tool`（standard）

- **title**：Agent 调用只读 HTTP JSON API 回答「某帖标题」  
- **goal/result**：对 mock/JSONPlaceholder 发 GET，打印标题字符串  
- **完整到**：`@tool get_post(id)` 或窄权限 wrapper + `create_agent` + invoke  
- **verification**：`external`（真网）或 `mock`（本地 http.server）  
- **limits**：不推荐默认放开 RequestsToolkit 全动词；Gallery 先做 GET-only  

### 5.6 `csv-aggregate-tool` + `write-csv-report`（basic/standard，可拆两案）

- **title**：从销售 CSV 汇总 SKU 销量并写出 `report.csv`  
- **goal/result**：工作目录出现报告文件；stdout 打印路径与行数  
- **完整到**：样例 CSV 入仓 + pandas/`csv` 模块聚合 + 写文件；可选外层 Agent  
- **verification**：`local`  
- **说明**：刻意**不**使用 `create_csv_agent`（experimental + 任意代码执行）  

### 5.7 `describe-image-standard`（basic，**基础入口：图像**）

- **title**：用标准 image content block 描述一张公网图  
- **goal/result**：打印一句中文描述  
- **完整到**：`content_blocks` 或标准 `{"type":"image","url":...}` + `init_chat_model`/`ChatOpenAI` invoke  
- **verification**：`external`  
- **对照**：替换 Ops `describe-image-url` 的 OpenAI-native `image_url` 为 v1 标准块（limits 注明 provider 差异）  

### 5.8 `audio-action-items`（standard）

- **title**：从短 WAV 提取待办事项  
- **goal/result**：打印 1+ 条待办  
- **完整到**：读文件 → base64 audio block → 支持音频的模型 → 文本待办  
- **verification**：`external`  
- **对照**：迁入 V1 案例；Ops 缺口补齐  

### 5.9 `video-clip-summarize`（advanced，可选第 9 案）

- **title**：对短 MP4 生成两句中文摘要  
- **goal/result**：摘要文本或清晰的「当前模型不支持」分支  
- **完整到**：video block + Gemini（或文档声明的支持方）+ 样片  
- **verification**：`external` / `partial`  

### 5.10 `tool-return-image-block`（advanced，可选）

- **title**：工具返回页面截图 image 块，模型据此描述 UI  
- **goal/result**：最终回答提到截图中的可见元素  
- **完整到**：`@tool` 返回 `[{"type":"text"},{"type":"image",...}]` + Agent 一轮  
- **verification**：`external`（依赖模型接受 tool 多模态结果）  

**本域强制基础入口覆盖核对**：基本数据库查询 ✅；NL→SQL 完整 Agent ✅；图像 ✅；工具封装（与数据结合）✅。

---

## 6. 发现的缺口

### 相对现有两仓库

| 缺口 | 严重度 | 说明 |
|---|---|---|
| **完整 SQL Agent（list/schema/query + create_agent）** | P0 | Ops RESEARCH 已标；V1 仅有受控 NL→筛选，不是自由 SQL 循环 |
| **基本数据库查询作为独立「无 LLM」入口在 Ops 缺失** | P0 | Ops 只有 `sqlite-order-tool`；缺 `SQLDatabase`/固定报表叙事 |
| **外部 HTTP/REST 工具案例** | P0 | 两仓库天气工具均为假实现；无真实/mock HTTP |
| **文件生成（CSV/报告写出）** | P1 | 完全空白 |
| **结构化表数据转换（CSV→聚合）** | P1 | 空白；且不宜搬 experimental CSV Agent |
| **标准 multimodal content blocks** | P1 | Ops 图像案例仍用 provider-native `image_url` |
| **音频** | P1 | V1 有、Ops 无 |
| **视频** | P2 | 均无 |
| **工具返回多模态** | P2 | 官方已文档化，仓库无案例 |
| **MCP 新 API（`langchain.mcp.MCPAdapter`）** | P1 | V1 用 `langchain-mcp-adapters`；需迁移说明案例 |
| **SQL 只读护栏独立案例** | P1 | 仅散落在 limits 文案 |

### 相对官方能力（2026-12）

1. 官方主推 `create_agent` + 自建 SQL tools；legacy `create_sql_agent` / `AgentExecutor` 仍存在于 community/classic → Gallery 必须标注 **过时**。  
2. 标准 content blocks（image/audio/video）与 `LC_OUTPUT_VERSION=v1` 已落地，旧教程大量 `image_url` → V2 案例应双轨说明。  
3. `langchain-community` 进入 sunset → 长期应减少对 `SQLDatabaseToolkit`/`RequestsToolkit` 的硬依赖，改为「薄封装可复制代码」。  
4. MCP：`langchain[mcp]>=1.4` 的 `MCPAdapter` 为新路径（beta）。  
5. Experimental pandas/CSV agent 仍广泛被二手教程引用，但与 V2「可运行且安全」目标冲突。

### 最高优先级缺口 Top 5（供主 Agent 排期）

1. **`sql-agent-chinook`**：完整 NL→SQL Agent（create_agent 时代）。  
2. **`sqlite-fixed-query`**：无 LLM 的基本数据库查询独立入口。  
3. **`http-json-api-tool`**：外部 API → 工具 → Agent 闭环。  
4. **`describe-image-standard` + `audio-action-items`**：多模态标准块与音频补齐（可视为并列 P0.5，排期时图像优先）。  
5. **`write-csv-report` / `csv-aggregate-tool`**：结构化数据转换与文件生成。

---

## 7. 版本及兼容性注意事项

| 主题 | 注意 |
|---|---|
| Python | `>=3.11`（与 SHARED_BRIEF 一致） |
| LangChain | PyPI 当前 **1.4.10**；Agents 用 `langchain.agents.create_agent` |
| LangGraph | **1.2.25**；SQL 教程仍安装 `langgraph` 作为 agent 运行时依赖 |
| 过时 API | `create_sql_agent` → `AgentExecutor`（classic/community）；旧 LCEL 拼 SQL chain；`QuerySQLDataBaseTool` 旧类名；OpenAI-only `image_url` 作为**唯一**写法 |
| 推荐 API | `@tool`（`langchain.tools`）、`SQLDatabaseToolkit.get_tools()`（过渡）、标准 `content_blocks`、`init_chat_model`、`MCPAdapter` |
| community | `langchain-community` **0.4.2** 仍可用但 sunset；案例 `packages[]` 写明，并在 `limits` 提示可内联自研 |
| 多模态支持矩阵 | 标准 blocks：Anthropic / AWS / OpenAI / Google GenAI / Ollama 等（以 releases/v1 页为准）；音频/视频按 provider 裁剪案例 |
| 验证分层 | `local`：固定 SQL、参数化 tool、CSV 写出、MCP stdio；`external`：SQL Agent、HTTP、图像/音频/视频；`mock`：本地 HTTP；`partial`：视频在部分模型 |
| 安全默认 | SQL：只读角色、表白名单、禁 DML、强制 LIMIT；HTTP：GET-only、allowlist host；禁止默认 `allow_dangerous_requests=True` 的全开 RequestsToolkit 作为入门案 |
| 与其他 Agent 边界 | 纯 Agent 编排/HITL → D；纯 RAG → B；纯 PDF 解析 → C；本域保留「查库/调 API/出文件/看图听音」成果型案例 |

---

## 附录：建议案例 ID 速查（实现队列）

```text
sqlite-fixed-query          basic     local      # 基本数据库查询
sqlite-order-tool           basic     local
nl-filter-sql               standard  external
sql-agent-chinook           advanced  external   # 完整 SQL Agent
sql-readonly-guard          standard  local/mock
http-json-api-tool          standard  mock|external
validated-pricing-tool      basic     local      # 可与 F/common 共享
multi-tool-data-agent       standard  external
csv-aggregate-tool          basic     local
write-csv-report            standard  local
describe-image-standard     basic     external
screenshot-extract-fields   standard  external
audio-action-items          standard  external
video-clip-summarize        advanced  external|partial
tool-return-image-block     advanced  external
mcp-tool-bridge             standard  local
```
