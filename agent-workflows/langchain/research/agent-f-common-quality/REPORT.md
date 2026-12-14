# Agent F — 通用能力、质量与生态审查

> 调研日：2026-12-14 · 口径：Python ≥3.11，LangChain / LangGraph 1.x（实测 PyPI：`langchain==1.6.0`，`langchain-core==1.9.4`，`langgraph==1.3.3`，`langsmith==0.16.12`）

---

## 1. 调研范围

本报告覆盖 **跨域可复用的完整操作**（非 API 碎片），以及官方生态中对 Gallery 重要、但其他域报告容易漏掉的基础能力。

| 主题 | 调研重点 |
|---|---|
| 模型配置与切换 | `init_chat_model`、超时/重试、`model.profile`、提供商切换、fallback |
| Prompt 与 Message | `ChatPromptTemplate`、消息类型、`trim_messages`、content blocks、`usage_metadata` |
| Streaming | `model.stream`、Agent/Graph `stream_mode`（updates / messages / custom）、`stream_usage`、禁用流式 |
| Token 使用 | 单次 `usage_metadata`、跨调用聚合（`UsageMetadataCallbackHandler`）、流式用量 |
| 缓存 | 提供商隐式缓存、`prompt_cache_key`、Anthropic/Bedrock Prompt Caching Middleware |
| 异常处理 | `with_fallbacks`、`with_retry`、`return_exceptions`、`ModelRefusalError`、节点级重试 |
| 并发 | `batch`/`abatch` + `max_concurrency`、图内并行、`InMemoryRateLimiter` |
| Observability | LangSmith runs/traces/threads、tags/metadata/`user_id`/`thread_id` |
| Tracing | 环境变量自动追踪、`@traceable`、父子 run、core≥1.2.4 用量字段变更 |
| Evaluation | 本地 `evaluate(upload_results=False)`、Dataset + Experiment、evaluators、repetitions |
| 测试 | `GenericFakeChatModel` / `FakeListChatModel`、pytest `integration` marker、结构断言 |
| LangSmith | Tracing + Evaluation + Monitoring；Agent/Environment 分区 |
| 部署与生产 | `langgraph.json` + CLI（`dev`/`up`/`deploy`）、LangSmith Deployment / Agent Server |
| 生态审查 | Middleware、RateLimiter、Model profiles、AgentEvals、Callbacks、生产限流与成本 |

**对照资产（只读）**

- V1 `langchain-gallery/`：`common`（models/messages/state）+ `evaluation`（quality/trace）；约 42 案例。
- Ops `langchain-ops-gallery/`：`common`（models/messages/tools/quality）；通用侧更少但粒度更完整。

---

## 2. 具体任务清单

| 任务 | 希望结果 | 关键组件 | 依赖 | 现有覆盖 | 建议案例 ID |
|---|---|---|---|---|---|
| 用 `init_chat_model` 完成带超时的首次调用 | 终端打印完整回复 + 超时配置可见 | `init_chat_model` | API Key | Ops: `first-chat-model`；V1: `configure-model`（偏 ChatOpenAI） | `init-chat-model-timeout` |
| 同一入口切换 OpenAI/Anthropic 模型名 | 两次调用均成功，打印 provider | `init_chat_model` + extras | 双 Key 或 mock | **缺口**（两仓库均无跨提供商切换完整例） | `switch-provider-init-model` |
| 主链路超时后回退备用 Runnable | 仍得到可用输出 | `with_fallbacks` | 无（可本地模拟） | V1 `fallback-model`；Ops `model-fallback-chain` | 保留并升级为真实模型 + Fake |
| 模型调用失败后指数退避重试成功 | 第 N 次成功，打印尝试次数 | `with_retry` / ModelRetryMiddleware | Fake 可本地 | V1 仅有图节点 `retry-graph-node`；**无 Runnable 级 with_retry** | `model-with-retry-backoff` |
| 客户端限流后再批量调用 | 无 429；耗时体现限流 | `InMemoryRateLimiter` + `batch` | API 或 Fake | **缺口** | `rate-limit-then-batch` |
| 批量独立输入并限制并发，部分失败不中断 | 成功项与 Exception 类型列表 | `batch(..., return_exceptions=True)` | 无 | V1 `batch-prompts`（RunnableLambda，非模型） | `batch-prompts-return-exceptions`（升级为 Fake 模型） |
| 流式打印聊天 token 并汇总完整消息 | 逐块输出 + `sum(chunks)` 等价 invoke | `model.stream` / `AIMessageChunk` | API Key | V1 `stream-tokens`；Ops `stream-chat-tokens` | 保留；补「汇总 chunk」说明 |
| Agent/Graph 多 stream_mode 同时输出 | 同一运行打印 updates + messages | `stream(..., stream_mode=[...])` | API 或本地图 | V1 仅有 `stream-progress`（custom）；**无 messages+updates 组合** | `stream-modes-updates-messages` |
| 流式调用仍拿到 token 用量 | 最后一 chunk / 汇总含 `usage_metadata` | `stream_usage=True`（OpenAI） | API Key | **缺口** | `stream-with-usage-metadata` |
| 读取单次调用 usage_metadata | 打印 input/output/total | `AIMessage.usage_metadata` | API Key | V1 `token-usage` | 保留 |
| 跨两次/两模型聚合 token | 打印按模型名分组的累计字典 | `UsageMetadataCallbackHandler` | API Key | **缺口** | `aggregate-token-usage-callback` |
| 长 system prompt 二次调用命中缓存 | 打印 `cache_read` > 0 或缓存标记 | `prompt_cache_key` / Anthropic `cache_control` / Middleware | API Key + 足够长前缀 | **缺口（两仓库均无）** | `prompt-cache-hit-demo` |
| 按 token 预算裁剪历史后再调用 | 裁剪前后消息数/估 token 对比 | `trim_messages` | 无 | V1 `trim-messages`；Ops `trim-chat-history` | 保留作基础入口 |
| 复用带变量的 Prompt 模板得到完整回复 | 填槽后模型输出固定格式句 | `ChatPromptTemplate` | API 或 Fake | V1 `prompt-template` | 保留；对齐 `langchain.messages` 新路径 |
| 打开 LangSmith 追踪一次真实调用 | 控制台回复 + 项目中有 run | `LANGSMITH_TRACING` + 自动 instrumentation | LangSmith Key | Ops `langsmith-trace-call`；V1 `trace-runs`（偏 @traceable 父子） | 合并升级：`langsmith-env-trace-call` |
| 为 trace 附加 tags/metadata/thread_id | UI 可按 tag / thread 过滤 | `config={"tags","metadata"}` | LangSmith Key | **缺口**（仅有最小追踪） | `langsmith-tags-thread-metadata` |
| 本地离线精确匹配评估 | 准确率 1.0，不上传 | `langsmith.evaluate(..., upload_results=False)` | 无 | V1 `offline-regression` | 保留作基础入口 |
| 创建 Dataset 并跑 Experiment + 自定义 evaluator | 实验页有分数；控制台打印 summary | `Client.create_dataset` + `evaluate` | LangSmith Key | **缺口**（无 Dataset/Experiment 完整例） | `langsmith-dataset-experiment` |
| 用 Fake 模型单测 Agent 工具环 | pytest 断言工具名与最终文本 | `GenericFakeChatModel` + `create_agent` | 无 | **缺口** | `fake-model-agent-unit-test` |
| pytest 分离 integration 标记 | 默认不跑 API；`-m integration` 才跑 | pytest markers | 可选 Key | **缺口** | `pytest-integration-marker-smoke` |
| 本地 `langgraph dev` 起 Agent Server 并调一次 | HTTP/SDK 拿到 invoke 结果 | `langgraph.json` + CLI | Docker 可选 | **缺口（两仓库均无部署）** | `langgraph-dev-local-server` |
| 检索 Recall@k / 引用接地等质量守卫 | 数值或非法引用列表 | 纯 Python 评估 | 无 | V1 `retrieval-recall`；Ops `citation-grounding-guard` | 保留；归入 quality 通用组 |

**清单行数：22（≥12）**

---

## 3. 分类建议

建议 V2 将「通用操作」定为 **kind=common** 的一级域（Ops 方向），与 outcome 域并列；避免 V1 把 token/trace 塞进独立 `evaluation` 顶栏却与 common 割裂。

| domain | group | level 建议 | 说明 |
|---|---|---|---|
| `common` | `models` | basic → standard | 初始化、超时、切换、fallback、retry、rate limit、profile |
| `common` | `messages` | basic → standard | Prompt 模板、trim、content blocks、structured refusal 感知 |
| `common` | `streaming` | basic → advanced | token 流、多 mode、stream_usage、custom writer、禁流 |
| `common` | `usage-cache` | standard → advanced | usage_metadata、回调聚合、prompt caching |
| `common` | `resilience` | standard | fallbacks、retry、return_exceptions、限流 |
| `common` | `observability` | basic → standard | env 追踪、tags/metadata、thread、@traceable |
| `common` | `evaluation` | basic → advanced | 本地回归、Dataset experiment、自定义 evaluator |
| `common` | `testing` | basic → standard | Fake 模型单元测、integration marker |
| `common` | `deploy` | standard → advanced | langgraph.json、本地 Agent Server、生产注意点 |

**与 SHARED_BRIEF 的对应**：Brief 中「模型配置、Prompt/Message、Streaming、并发、异常处理、评估与观测」均落入上表；Tool / Structured Output / Memory / Checkpoint / Middleware / HITL 由其他 Agent 主写，本报告仅在生态审查中点名交叉引用，避免重复造碎片案例。

---

## 4. 重要官方来源

均于 2026-12-14 实际查阅：

| URL | 用途 |
|---|---|
| https://docs.langchain.com/oss/python/langchain/models | 模型初始化、streaming、token usage、prompt caching、UsageMetadataCallbackHandler、profiles |
| https://docs.langchain.com/oss/python/langchain/streaming | Agent/Graph stream modes、禁用 streaming、多 mode 并行消费 |
| https://docs.langchain.com/oss/python/langchain/messages | 消息类型、`usage_metadata`、content blocks |
| https://docs.langchain.com/oss/python/integrations/chat/openai | `stream_usage`、OpenAI `prompt_cache_key` 与 cache_read |
| https://docs.langchain.com/oss/python/integrations/middleware/anthropic | `AnthropicPromptCachingMiddleware`（Agent 级缓存） |
| https://docs.langchain.com/langsmith/observability-concepts | runs / traces / threads / trajectories；tags、metadata、user_id |
| https://docs.langchain.com/langsmith/trace-with-langchain | LangChain 自动追踪与环境变量 |
| https://docs.langchain.com/langsmith/evaluate-llm-application | Dataset + `evaluate` / evaluators / max_concurrency |
| https://docs.langchain.com/langsmith/handle-model-rate-limiting | `InMemoryRateLimiter`、`with_retry`、评估并发 |
| https://docs.langchain.com/oss/python/langchain/test/unit-testing | Fake 模型、`create_agent` 单测、InMemorySaver |
| https://docs.langchain.com/oss/python/langchain/test/integration-testing | pytest integration marker、结构断言、控本 |
| https://docs.langchain.com/langsmith/deploy-overview | LangSmith Deployment / Agent Server 托管选项 |
| https://docs.langchain.com/langsmith/cli | `langgraph dev` / `up` / `deploy` / `build` |
| https://docs.langchain.com/oss/python/releases/changelog | 1.x 演进（middleware、profiles、streaming v3 等） |
| https://github.com/langchain-ai/langchain/discussions/34690 | `langchain-core`≥1.2.4 起 LangSmith token/流式 input 追踪字段要求 |

---

## 5. 典型完整案例候选

每个候选均为「一件具体事情的最小完整实现」；标明完整度与验证方式。

### C1. `init-chat-model-timeout`（基础入口）
- **做什么**：用 `init_chat_model` 配置模型名 + timeout，完成一次问答并打印回复。
- **完整到**：env → 初始化 → invoke → 打印 text；可选打印 `model.profile` 关键字段。
- **验证**：`external`（需 API Key）；可用 Fake 做 `local` 平行例。

### C2. `stream-chat-tokens-gather`（基础入口）
- **做什么**：流式打印 token，同时 `chunk` 累加成完整 `AIMessage`，与非流式语义对齐。
- **完整到**：stream 循环 + gather + 最终字符串断言非空。
- **验证**：`external`；Fake 可 `local`。

### C3. `trim-then-ask`（基础入口）
- **做什么**：构造超长历史 → `trim_messages` → 再调用模型（或 Fake）→ 对比裁剪前后条数。
- **完整到**：历史构造 + trim + 调用 + 对比输出；非仅演示 trim API。
- **验证**：`local`（Fake）或 `external`。

### C4. `model-fallback-on-timeout`
- **做什么**：主模型/主 Runnable 抛超时 → `with_fallbacks` 走备用路径，仍得到业务可用字符串。
- **完整到**：故意失败 + 指定 `exceptions_to_handle` + 成功输出。
- **验证**：`local`（推荐）；现有两仓库已有骨架可升级。

### C5. `rate-limit-batch-classify`
- **做什么**：对 5 条短文本做分类式调用：挂 `InMemoryRateLimiter`，`batch` + `max_concurrency`，打印结果列表与墙钟时间。
- **完整到**：限流器 + 批量 + 可观察耗时；体现生产控速。
- **验证**：`external` 或 Fake+`partial`。

### C6. `aggregate-token-usage-callback`
- **做什么**：同一 `UsageMetadataCallbackHandler` 下调用两个模型（或两次），打印按模型聚合的 `usage_metadata`。
- **完整到**：callbacks 注入 → 多调用 → 打印聚合字典（含 cache 字段若有）。
- **验证**：`external`。

### C7. `prompt-cache-second-hit`
- **做什么**：构造足够长的稳定 system 前缀，连续两次调用；第二次打印 `input_token_details.cache_read`（OpenAI `prompt_cache_key` 或 Anthropic middleware）。
- **完整到**：长前缀 + 两次 invoke + 读取缓存字段；注明阈值与提供商差异。
- **验证**：`external`（强依赖提供商行为，可能 `partial`）。

### C8. `stream-modes-agent-progress`
- **做什么**：对小型 StateGraph/Agent 使用 `stream_mode=["updates","messages"]`（或加 `custom`），终端同时展示节点更新与 token。
- **完整到**：可运行图 + 双 mode 消费循环 + 可辨识的两类事件。
- **验证**：图逻辑可 `local`；带真模型为 `external`。

### C9. `langsmith-dataset-experiment`
- **做什么**：`create_dataset` + `create_examples` → 目标函数 → 自定义 exact-match evaluator → `evaluate` → 打印实验分数；可选 `upload_results`。
- **完整到**：数据集生命周期 + 实验跑通 + 分数输出（非仅 trace 一枪）。
- **验证**：`external`（LangSmith）；可用 `upload_results=False` 降为 `local` 变体（对齐现有 offline-regression）。

### C10. `fake-model-agent-unit-test`
- **做什么**：子类化 `GenericFakeChatModel`（实现 `bind_tools`）→ `create_agent` → 脚本化 tool_call 再最终回答 → pytest 断言工具名与最终文本。
- **完整到**：可复制的测试文件 + 无 Key 绿测。
- **验证**：`local`。

### C11. `langsmith-tags-thread-metadata`
- **做什么**：一次多轮或两次 invoke，携带 `tags`、`metadata`（含 `thread_id`/`user_id`），并在说明中指引 UI 过滤位置。
- **完整到**：env 追踪开 → 带 config 调用 → 控制台确认 run 发出（可用 Client 读回做强验证）。
- **验证**：`external`。

### C12. `langgraph-dev-local-server`
- **做什么**：最小 `langgraph.json` + 图入口 → `langgraph dev`（或文档等价本地起服）→ 用 SDK/HTTP 调一次 `/invoke` 得到 JSON 结果。
- **完整到**：配置文件 + 图代码 + 调用脚本/命令；说明与 Cloud Deploy 的边界。
- **验证**：`local`（需 CLI）；部署到 Cloud 为 `external`/`unverified` 旁注。

**案例候选数：12（≥8）**

---

## 6. 发现的缺口

### 6.1 相对现有两仓库

| 缺口 | V1 | Ops | 严重度 |
|---|---|---|---|
| Prompt caching（提供商 key / middleware / cache_read） | 无 | 无 | **P0** |
| `UsageMetadataCallbackHandler` 跨调用聚合 | 仅单次 `token-usage` | 无 | **P0** |
| `stream_usage=True` 流式用量 | 无 | 无 | **P0** |
| Dataset + Experiment 在线评估 | 仅本地 `offline-regression` | 无 | **P0** |
| Fake 模型单元测试完整例 | 无 | 无 | **P0** |
| `InMemoryRateLimiter` + `with_retry` | 无（仅 fallback / 图节点 retry） | 无 | **P1** |
| 多 `stream_mode` 组合消费 | 仅 custom progress / 单 token 流 | 仅 token 流 | **P1** |
| LangSmith tags / metadata / thread_id / user_id | 最小 `@traceable` / env | 最小 env 追踪 | **P1** |
| `langgraph` CLI / Agent Server 本地部署 | 无 | 无 | **P1** |
| `init_chat_model` 跨提供商切换 + `profile` | 偏 ChatOpenAI 配置 | 有 first-chat 但无切换 | **P2** |
| pytest integration 分层 | 无正式测试教学案例 | 无 | **P2** |
| `ModelRefusalError` / structured refusal 处理 | 无 | 无 | **P2** |
| 生产回调与成本看板衔接（Monitoring） | 无 | 无 | **P2** |

V1 已有但偏「碎片/演示骨架」、建议 V2 **升格为完整操作** 的项：`batch-prompts`（非模型）、`configure-model`（未用现代 factory）、`stream-tokens`（未 gather、无 usage）、`trace-runs`（未覆盖 tags/thread）。

Ops 已有优质骨架可直接迁入 V2 common：`first-chat-model`、`model-fallback-chain`、`stream-chat-tokens`、`trim-chat-history`、`langsmith-trace-call`、`citation-grounding-guard`。

### 6.2 相对官方能力（生态审查 — 其他域易漏）

以下能力对 Gallery「可复制到生产」很关键，但通常不会出现在 Agent/RAG/提取/工作流主线报告里：

1. **Prompt Caching 全家桶**（隐式节省、OpenAI `prompt_cache_key`、Anthropic/Bedrock Middleware）— 成本与延迟核心，属 common 而非模型集成小品。
2. **Rate limiting + retry 组合**（`InMemoryRateLimiter`、`with_retry`、评估侧 `max_concurrency`）— 生产抗 429 的标准动作。
3. **Token 聚合与缓存字段**（`UsageMetadataCallbackHandler`、`input_token_details.cache_read`）— 计费与优化闭环。
4. **LangSmith 观测数据模型**（run/trace/thread/trajectory；agent environments：Production/Staging/Development/Local）— 比「打开 tracing=true」深一层。
5. **Evaluation 产品面**（Dataset、Experiment、repetitions、summary_evaluators、`LANGSMITH_TEST_CACHE`）— 质量门禁，不是离线脚本附赠。
6. **官方测试栈**（Fake chat models、integration markers、对结构而非全文断言、AgentEvals 轨迹评估）— Gallery 自身验证与用户落地共用。
7. **部署运行时**（`langgraph.json`、Agent Server、`langgraph deploy`、standalone Docker）— 「案例能跑」与「服务能上」之间的断层。
8. **Model profiles（langchain≥1.1）** — 按能力动态选模型/开关工具，避免硬编码提供商假设。
9. **Streaming 生产细节** — 多 mode、多 Agent 场景 `streaming=False` / `disable_streaming`、OpenAI 流式用量 opt-in。
10. **Tracing 兼容性** — `langchain-core` <1.2.4 在 LangSmith 上可能丢 token/cost/流式 input（见官方 Discussion #34690）；案例需钉版本下界。

### 6.3 建议 V2 优先补齐（Top 5）

1. **Prompt cache 命中可观测案例**（`prompt-cache-second-hit`）
2. **跨调用 Token 聚合**（`aggregate-token-usage-callback`）+ **流式用量**（`stream-with-usage-metadata`）
3. **LangSmith Dataset Experiment**（`langsmith-dataset-experiment`）
4. **Fake 模型 Agent 单测**（`fake-model-agent-unit-test`）
5. **限流 + 重试 + 批量并发**（`rate-limit-then-batch` / `model-with-retry-backoff`）与 **本地 Agent Server**（`langgraph-dev-local-server`）

---

## 7. 版本及兼容性注意事项

| 项 | 注意 |
|---|---|
| 调研时 PyPI | `langchain==1.6.0`，`langchain-core==1.9.4`，`langgraph==1.3.3`，`langsmith==0.16.12` |
| Gallery 锁版本建议 | 与 Brief 一致：`langchain>=1,<2`，`langgraph>=1,<2`，`langsmith>=0.4,<1`；**额外建议 `langchain-core>=1.2.4`**（LangSmith usage/streaming input）；评估 API 文档常写 `langsmith>=0.3.13` |
| 推荐入口 | `langchain.chat_models.init_chat_model`、`langchain.agents.create_agent`、LangGraph `StateGraph`；标注过时：`AgentExecutor`、旧教程碎片化 LCEL「只教算子不交付结果」 |
| Messages / Middleware | 新文档路径在 `langchain.messages`、`langchain.agents.middleware`；案例勿再只引用已迁移的旧 import 而不说明 |
| Model profiles | 需 `langchain>=1.1`；缺失时可传入自定义 `profile` |
| Streaming | Graph/Agent 侧以 `stream_mode` 为准；模型侧 `stream`/`astream`；部署到 LangSmith 时注意对不需下发的模型设 `streaming=False` |
| OpenAI 流式用量 | 默认可能不带 usage；需 `stream_usage=True` |
| Prompt cache | 通常有最小 token 门槛（如 OpenAI 常见 ≥1024）；短 prompt 案例会「看起来失败」——必须在 limits 写明 |
| `evaluate` 并发默认 | `langsmith` 0.2.0+ 起 `max_concurrency` 默认 `0`（顺序）；文档示例常显式设 4 |
| 环境变量 | 优先 `LANGSMITH_TRACING` / `LANGSMITH_API_KEY` / `LANGSMITH_PROJECT`；旧 `LANGCHAIN_*` 仍可能出现在材料中，案例应写现代名并注释别名 |
| 部署命名 | 「LangGraph Platform」已更名为 **LangSmith Deployment**；案例文案用新名，refs 可注明旧称 |
| Python | Brief 要求 ≥3.11；当前包元数据多为 ≥3.10，Gallery 仍按 3.11 验收 |
| 验证分层 | `local`：Fake / 纯 Runnable / 离线 evaluate；`external`：模型 Key、LangSmith、真实缓存；`partial`：依赖提供商缓存命中等非确定行为 |

### 过时 / 易误导写法（案例写作时避免）

- 仅展示 `.stream()` 一行、无业务结果与 gather。
- 把 Callback 调试打印当成 Observability 完整案例（应落到 LangSmith run 可查）。
- 用精确字符串断言 LLM 自由文本作为「集成测试通过」标准（官方建议断言结构/工具轨迹）。
- 假设所有提供商在 stream 中都返回 token（不成立）。

---

## 附录：与其他 Agent 的边界

| 交给其他域主写 | 本报告只交叉引用 |
|---|---|
| Agent 中间件全套（PII、摘要、HITL 中间件） | 缓存 Middleware、Retry Middleware |
| Checkpoint / 多轮 Memory 产品案例 | 测试里的 `InMemorySaver` |
| RAG 评估指标深化 | Recall@k、citation guard 作为 quality 通用模板 |
| 工具 schema / MCP | 工具校验已有 Ops 案例，不重复 |
| 多模态 content 构造细节 | Message content blocks 仅在 messages 组点到为止 |
