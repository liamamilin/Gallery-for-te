# Build D — 工作流案例验证记录

验证日：2026-12-14  
解释器：`langchain-gallery-v2/.venv312/bin/python`（langgraph 1.3.3）  
环境：无外部 API Key；四案均为纯规则 / LangGraph 本地执行。

工作目录：

```bash
cd /Volumes/个人资料/2026/开发项目/一次性应用/langchain-gallery-v2
```

---

## 1. `basic-linear-workflow`

| 项 | 值 |
|---|---|
| 命令 | `.venv312/bin/python examples/basic_linear_workflow.py` |
| 退出码 | `0` |
| 输出摘要 | `OK|#42|VIP` |
| verification | **local** |

---

## 2. `intent-conditional-router`

| 项 | 值 |
|---|---|
| 命令 | `.venv312/bin/python examples/intent_conditional_router.py` |
| 退出码 | `0` |
| 输出摘要 | 两行：`FAQ: 签收后 30 天可退货` / `TICKET: 已创建人工工单` |
| verification | **local** |

---

## 3. `graph-parallel-join`

| 项 | 值 |
|---|---|
| 命令 | `.venv312/bin/python examples/graph_parallel_join.py` |
| 退出码 | `0` |
| 输出摘要 | `缺货；配送较慢` |
| verification | **local** |
| 实现约束 | `START` 双出边 + `add_edge(["stock","delivery"], "join")`；未使用 `RunnableParallel` |

---

## 4. `human-approve-action`

| 项 | 值 |
|---|---|
| 命令 | `.venv312/bin/python examples/human_approve_action.py` |
| 退出码 | `0` |
| 输出摘要 | `paused_payload {'action': 'refund', 'amount': 500}`；随后 `{'amount': 500, 'status': 'refunded:500'}` |
| verification | **local** |
| 实现约束 | `interrupt` + `InMemorySaver` + `Command(resume="approve")` |

---

## 汇总

| 案例 ID | status |
|---|---|
| basic-linear-workflow | local |
| intent-conditional-router | local |
| graph-parallel-join | local |
| human-approve-action | local |
