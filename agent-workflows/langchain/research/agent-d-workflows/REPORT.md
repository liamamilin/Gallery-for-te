# Agent D — 工作流、状态与执行控制（第一轮调研）

调研日：2026-12-14  
口径：Python `>=3.11`；PyPI 当前 `langgraph==1.3.3`（`requires_python>=3.11`）；官方文档路径以 `docs.langchain.com/oss/python/langgraph/*` 为准。

---

## 1. 调研范围

本 Agent 覆盖 **LangGraph 编排与执行控制**，目标是让用户按「想完成的事情」找到可复制、可本地跑通的完整案例。强制主题：

| 主题 | 调研要点 |
|---|---|
| LangGraph 基础工作流 | `StateGraph` + `TypedDict`/`MessagesState`、`START`/`END`、compile、invoke；**必须有独立「基本工作流」入口案例** |
| Node 与 Edge | 节点函数返回 partial update；固定边 `add_edge`；多入边 join |
| 条件路由 | `add_conditional_edges`；路由函数返回节点名 / `END` / 列表；与 `Command` 二选一勿混用 |
| 并行执行 | 同一 super-step 多出边；`Send` 动态 fan-out（map-reduce）；reducer（`Annotated[..., operator.add]`） |
| 状态传递 | channels、last-write-wins vs reducer；节点只返回增量 |
| Checkpoint | `InMemorySaver` / `SqliteSaver` / `PostgresSaver`；`thread_id`；超步边界 |
| 中断与恢复 | `interrupt()` + `Command(resume=...)`；checkpointer 必需；v1 `__interrupt__` vs v2 `result.interrupts` |
| 人工介入 | HITL 审批、编辑 state 后继续、多 interrupt |
| 循环与重试 | 条件边回边形成循环 + 终止条件；节点级 `RetryPolicy`；失败后 `invoke(None)` 续跑 |
| 多步骤任务 | prompt chaining / 顺序流水线；门控（gate）后再继续 |
| 持久化执行 | 跨进程 SQLite/Postgres；故障恢复；pending writes |
| 工作流与 Agent 组合 | 确定性节点 + `create_agent` 节点；Agent 作为子图；勿再推 `create_react_agent` / `AgentExecutor` |

对照资产（只读）：

- V1 `langchain-gallery/`：`workflows` 域含 routing / parallel / interrupt / sqlite-checkpoint / retry / conversation / stream / deep-agent
- Ops `langchain-ops-gallery/`：intent-router、human-approve-refund、multi-turn-thread；并行案例实际是 LCEL `RunnableParallel`，非 StateGraph

---

## 2. 具体任务清单

| 任务 | 希望结果 | 关键组件 | 依赖 | 现有覆盖 | 建议案例 ID |
|---|---|---|---|---|---|
| 从零搭一条线性多步流水线 | invoke 后状态含逐步字段且最终 summary 可打印 | `StateGraph`, `add_node`, `add_edge`, `START`/`END` | 无 Key | **缺口**：两仓库均无「基本工作流」独立入口；直接从路由/并行切入 | `basic-linear-workflow` |
| 用 TypedDict 在节点间传状态 | 下游读到上游写入的字段 | channels / partial update | 无 Key | 多案例隐含；缺「只讲状态传递」完整题 | `state-channels-pass` |
| 按业务标签条件路由 | 两路输入分别落到不同节点结果 | `add_conditional_edges` | 无 Key | V1 `graph-routing`；Ops `intent-router-workflow` | `intent-router-workflow`（保留并升级） |
| 固定边并行再 join | 两分支结果汇总成一句 | 多出边 + join 边 | 无 Key | V1 `parallel-branches`；Ops `parallel-price-stock` 为 LCEL | `graph-parallel-join` |
| 运行时动态 map-reduce | 列表每项派发一个 worker，reducer 合并 | `Send`, `Annotated` reducer | 无 Key | **缺口** | `send-map-reduce` |
| 节点内 Command 更新并路由 | 一次 return 同时改 state 与 goto | `Command(update=..., goto=...)` | 无 Key | **缺口**（仅 resume 用了 Command） | `command-route-update` |
| 进程内 checkpoint 多轮 | 同 `thread_id` 第二次 invoke 读到上次状态 | `InMemorySaver` | 无 Key | V1 `conversation-thread`；Ops `multi-turn-thread`（仍用 `MemorySaver` 别名） | `thread-checkpoint-memory` |
| SQLite 跨进程续跑 | 关连接再开仍累加/恢复 | `SqliteSaver` | 本地文件；无 Key | V1 `sqlite-checkpoint`（轻量）；Ops 仅文档提及 | `sqlite-durable-resume` |
| 人工审批后继续 | 暂停 → 打印 payload → resume 后最终状态 | `interrupt`, `Command(resume=...)` | 无 Key | V1 `approve-draft`；Ops `human-approve-refund` | `human-approve-action` |
| 循环直到质量门通过或达上限 | 有限次回边后结束并打印尝试次数 | 条件边回环 + counter | 无 Key（可 mock LLM） | **缺口**；仅有节点 `RetryPolicy` | `loop-until-pass` |
| 节点瞬时失败自动重试 | 第一次 Timeout 后第二次成功 | `RetryPolicy` | 无 Key | V1 `retry-graph-node` | `retry-transient-node` |
| 失败后从最近 checkpoint 续跑 | 制造节点失败 → `invoke(None)` 恢复 | checkpointer + 未完成任务 | 无 Key | **缺口** | `resume-after-node-error` |
| 时间旅行：回放/分叉 | `get_state_history` + fork 改 state 再跑 | `update_state`, history | 无 Key | **缺口** | `time-travel-fork` |
| 多步任务门控流水线 | generate → gate → improve → polish（规则门控） | chaining + conditional | 无 Key（规则版）；LLM 版需 Key | 官方 workflows-agents 有 LLM 版；仓库无完整规则版 | `gated-multistep-pipeline` |
| 工作流节点内嵌 Agent | 确定性预处理 → `create_agent` 节点 → 后处理 | `create_agent` + StateGraph | 需 API Key（可 mock tool） | **缺口**（Agent 与图分离） | `workflow-embeds-agent` |
| 子图复用与父图路由 | 编译子图作节点；可选 `Command.PARENT` | subgraphs | 无 Key | **缺口** | `subgraph-as-node` |
| 图内自定义进度流 | stream 打出自定义事件 | `get_stream_writer` | 无 Key | V1 `stream-progress` | `stream-custom-progress` |

合计任务行：**17**（≥12）。

---

## 3. 分类建议

建议 V2 将本域定为 outcome 域 **`workflows`（工作流与任务编排）**，并与 Ops 的 outcome 口径对齐；把「会话记忆 / HITL / Checkpoint」同时挂到 **common** 交叉标签，但案例本体仍按「完成一件编排事」归 workflows。

| domain | group | level | 放什么 |
|---|---|---|---|
| `workflows` | `basics` | basic | 线性流水线、状态字段传递、最小 compile/invoke |
| `workflows` | `branch` | basic → standard | 条件路由、Command 路由 |
| `workflows` | `parallel` | standard | 固定并行 join、`Send` map-reduce + reducer |
| `workflows` | `loops` | standard | 质量门循环、RetryPolicy、失败续跑 |
| `workflows` | `persistence` | basic → advanced | InMemory thread、SQLite 持久化、time travel |
| `workflows` | `hitl` | standard | interrupt / resume / 审批后副作用 |
| `workflows` | `compose` | advanced | 嵌入 `create_agent`、子图、确定性+智能体混合 |
| `common` | `checkpoint` / `approval` / `concurrency` | — | 跨域复用标签；案例仍完整可跑，不做 API 碎片页 |

相对 V1 taxonomy（conversation / orchestration / approval）：建议拆出 **basics** 与 **compose**，避免「第一个工作流」淹没在路由/审批下。  
相对 Ops taxonomy（仅 branch / parallel）：应扩展 **hitl、persistence、loops、compose**，否则 HITL/多轮仍挤在 agents 域，检索路径混乱。

---

## 4. 重要官方来源

均已实际查阅（2026-12-14）：

| URL | 用途 |
|---|---|
| https://docs.langchain.com/oss/python/langgraph/overview | LangGraph 定位：低层编排运行时；durable execution / HITL / persistence；最小图示例 |
| https://docs.langchain.com/oss/python/langgraph/graph-api | State / Node / Edge / super-step；`StateGraph` 编译；条件边与并行语义；勿混用静态边与 Command |
| https://docs.langchain.com/oss/python/langgraph/workflows-agents | Workflow vs Agent；prompt chaining、并行、路由、Evaluator-optimizer、Agent 模式官方范式 |
| https://docs.langchain.com/oss/python/langgraph/graph-api-send-command | `Send` map-reduce；`Command(update, goto)`；工具返回 Command；resume 反模式警告 |
| https://docs.langchain.com/oss/python/langgraph/interrupts | `interrupt()` 暂停语义；`Command(resume=...)`；checkpointer + `thread_id`；v2 `GraphOutput.interrupts` |
| https://docs.langchain.com/oss/python/langgraph/checkpointers | 线程、超步 checkpoint、pending writes、get_state / history、错误后续跑 |
| https://docs.langchain.com/oss/python/langgraph/persistence | Checkpointer vs Store；生产用 Sqlite/Postgres；`MemorySaver`/`InMemorySaver` 重启丢失 |
| https://docs.langchain.com/oss/python/langgraph/use-time-travel | replay / fork；`get_state_history` + `update_state` |
| https://docs.langchain.com/oss/python/langchain/multi-agent/custom-workflow | 在 StateGraph 节点内 `create_agent.invoke`；确定性+Agent 混合流水线 |
| https://pypi.org/project/langgraph/ | 版本钉扎：`1.3.3`，Python `>=3.11` |

补充：https://docs.langchain.com/oss/python/langgraph/use-subgraphs（子图 checkpointer 传播）、https://docs.langchain.com/oss/python/migrate/langgraph-supervisor（`create_react_agent`/`create_supervisor` → `create_agent` + tool-wrapped subagents）。

---

## 5. 典型完整案例候选

每个候选 =「一件具体事的最小完整实现」，含可验证输出。`verification` 建议值见 SHARED_BRIEF。

### 5.1 `basic-linear-workflow`（**基础入口，必须优先**）

- **title**：搭一条三节点订单处理流水线并打印最终摘要  
- **goal/result**：`validate → enrich → summarize`，打印 `summary` 如 `OK|#42|VIP`  
- **完整到**：单文件；TypedDict 状态；无 LLM；`compile().invoke` 一次跑通  
- **level**：basic · **verification**：`local`  
- **缺口意义**：两仓库均缺「第一个工作流」；现有入口从路由/并行/审批起跳过高

### 5.2 `intent-conditional-router`

- **title**：按工单意图走 FAQ 或人工工单分支  
- **goal/result**：两路输入分别输出 FAQ 文案与 TICKET 文案  
- **完整到**：`add_conditional_edges` + 映射表；可无 Key（关键字路由）  
- **level**：basic · **verification**：`local`  
- **现有**：接近 Ops `intent-router-workflow` / V1 `graph-routing`，V2 统一元数据与命名

### 5.3 `parallel-fan-in-summary`

- **title**：库存与物流并行检查后汇总一句结论  
- **goal/result**：`缺货；配送较慢` 类字符串  
- **完整到**：`START` 双出边 + 多入边 join（LangGraph 语义，非 LCEL）  
- **level**：basic/standard · **verification**：`local`  
- **现有**：V1 `parallel-branches`；Ops 同主题误用 `RunnableParallel`，应替换为图并行案例

### 5.4 `send-map-reduce-batch`

- **title**：对主题列表并行生成条目并 reducer 合并后选优  
- **goal/result**：`jokes` 列表长度=主题数，且有 `best_*` 字段  
- **完整到**：`Send` + `Annotated[list, operator.add]` + 汇聚节点；无 Key（查表 mock）  
- **level**：standard · **verification**：`local`  
- **缺口**：官方核心能力，两仓库均无

### 5.5 `command-update-and-goto`

- **title**：分类节点用 Command 同时写标签并跳转处理节点  
- **goal/result**：invoke 后状态含路由写入的 label 与处理节点后缀结果  
- **完整到**：无 `add_conditional_edges`；`Command[Literal[...]]` 注解；无 Key  
- **level**：standard · **verification**：`local`

### 5.6 `human-approve-then-act`

- **title**：退款/发信前 interrupt，批准后才执行副作用节点  
- **goal/result**：第一次 invoke 暂停并暴露 payload；`Command(resume="approve")` 后 `status=refunded:N`  
- **完整到**：checkpointer + thread_id + 审批后节点；可演示 reject 路径  
- **level**：standard · **verification**：`local`  
- **现有**：Ops/V1 已有雏形；V2 建议补 v2 interrupts 字段说明与「节点重跑」注释

### 5.7 `sqlite-thread-durable`

- **title**：用 SQLite checkpoint 跨「重新打开连接」累加任务计数  
- **goal/result**：第二次打开同一 DB/`thread_id` 后 total 正确累加  
- **完整到**：`langgraph-checkpoint-sqlite`；临时目录或固定 demo.db；无 Key  
- **level**：standard · **verification**：`local`  
- **现有**：V1 `sqlite-checkpoint`；可升级为「中断后跨进程 resume」加强版

### 5.8 `loop-quality-gate`

- **title**：生成→评审循环，直到通过或达到 max_attempts  
- **goal/result**：打印最终文本与 `attempts`；保证不无限循环  
- **完整到**：条件边回边 + 计数器；评审可用规则（`local`）或 LLM（`external`）  
- **level**：standard · **verification**：`local`（规则版）  
- **对应官方**：Evaluator-optimizer / workflows-agents 循环模式

### 5.9 `workflow-embeds-agent`

- **title**：规则预处理后调用工具 Agent，再规则后处理输出  
- **goal/result**：固定 query 下 Agent 调 mock 工具，最终 JSON/字符串含工具结果  
- **完整到**：StateGraph 节点内 `create_agent(...).invoke`；非纯 Agent、非纯图  
- **level**：advanced · **verification**：`external`（真实模型）或 `mock`（假模型/固定 tool 路径需说明）  
- **来源**：custom-workflow 官方模式

### 5.10（加分）`time-travel-fork-topic`

- **title**：从历史 checkpoint 分叉改 topic 重跑后续节点  
- **goal/result**：fork 后输出与原 thread 不同；原历史仍在  
- **完整到**：`get_state_history` + `update_state` + `invoke(None, fork_config)`  
- **level**：advanced · **verification**：`local`

**案例候选计数：10（≥8）**；其中 **5.1 为强制基础入口**。

---

## 6. 发现的缺口

### 相对现有两仓库

| 缺口 | 说明 | 优先级 |
|---|---|---|
| **无「基本工作流」独立入口** | V1/Ops 工作流入门是路由、并行或 HITL，缺少线性三节点「第一张图」 | P0 |
| **无 `Send` map-reduce** | 官方 Graph API 一等能力；动态扇出+reducer 完全缺失 | P0 |
| **`Command` 仅用于 resume** | 缺 `Command(update, goto)` 路由案例；易与条件边混用踩坑也未演示 | P0 |
| **无有限循环 / Evaluator-optimizer** | 仅有 `RetryPolicy`（节点异常重试），缺业务级「评审不通过再生成」 | P0 |
| **工作流+Agent 组合缺失** | Agent 案例与图案例割裂；官方已强调节点内 `create_agent` | P0 |
| Ops「并行」不是 LangGraph | `parallel-price-stock` 用 LCEL `RunnableParallel`，与 workflows 域叙事不一致 | P1 |
| **无 time travel / get_state_history** | 持久化只演示累加，不演示 replay/fork | P1 |
| **无失败后续跑 `invoke(None)`** | checkpointer 故障恢复官方主场景未落地 | P1 |
| **无子图案例** | subgraphs / `Command.PARENT` 未覆盖 | P1 |
| 命名漂移 | Ops 仍写 `MemorySaver`；官方主推 `InMemorySaver`（前者为别名） | P2 |
| interrupt API 文档口径 | 现有示例依赖 v1 `__interrupt__`；文档已推 v2 `version="v2"` / `result.interrupts` | P2 |
| Deep Agents 案例偏报告生成 | V1 `deep-agent-report` 属高级 harness，不宜充当「基本工作流」 | 信息性 |

### 相对官方能力（2026-12 文档）

- 已覆盖雏形：条件边、固定并行 join、InMemory/SQLite checkpoint、interrupt HITL、RetryPolicy、stream writer、多轮 thread。  
- 官方强调但仓库弱/无：`Send`、`Command` 控制流、time travel、durable 故障恢复、subgraphs、workflows↔agents 组合、Evaluator-optimizer 循环。  
- 过时 API 警示：勿新建 `AgentExecutor` / `create_react_agent` / `langgraph-supervisor` 案例；组合路径用 `langchain.agents.create_agent`。

---

## 7. 版本及兼容性注意事项

| 项 | 注意 |
|---|---|
| 运行时 | Python `>=3.11`；`langgraph` 1.x（调研时 PyPI **1.3.3**）；配套 `langgraph-checkpoint*` 随主包约束（1.3.3 → `langgraph-checkpoint>=4.3,<5`） |
| Checkpointer 命名 | 新代码用 `InMemorySaver`；`MemorySaver` 仅为别名，文档/案例应统一 |
| 持久化包 | 本地演示：`langgraph-checkpoint-sqlite`；生产：`PostgresSaver`（独立包）；二者均需显式 `thread_id` |
| Interrupt 恢复 | 必须 compile 时带 checkpointer；恢复用 `Command(resume=...)`；**被中断节点会从开头重跑**（副作用需幂等） |
| 调用语义 | 同一 `thread_id` 再 `invoke(普通输入)` ≠ resume；resume 必须 `Command`；错误后续跑常用 `invoke(None, config)` |
| 边与 Command | 同一节点不要同时挂静态/条件边又返回 `Command` 路由，可能双路径执行 |
| 并行写同一 key | 必须 reducer，否则 `InvalidUpdateError`；`Send` worker 输入可以是局部 schema |
| Agent API | 优先 `langchain.agents.create_agent`；返回的也是可 checkpoint 的图，但「显式编排」仍用手写 `StateGraph` |
| 验证分层 | 图结构/HITL/checkpoint/Send/循环规则版 → `local`；嵌入真实 LLM Agent → `external`；假工具固定路径 → `mock` |
| 与 LCEL 边界 | 并行/分支教学应落在 StateGraph；避免用 `RunnableParallel` 冒充「LangGraph 工作流」案例 |

---

## 附录：建议落地优先级（给主 Agent）

1. `basic-linear-workflow`  
2. `send-map-reduce-batch`  
3. `command-update-and-goto`  
4. `loop-quality-gate`  
5. `workflow-embeds-agent`  

其次：`sqlite` 跨进程 interrupt resume、`time-travel-fork`、把 Ops 并行案例改为真正的图并行、统一 `InMemorySaver` 与 interrupt v2 说明。
