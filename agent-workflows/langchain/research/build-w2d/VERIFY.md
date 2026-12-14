# Build W2-D — 工作流 Send / Command / 循环验证记录

验证日：2026-12-14  
解释器：`langchain-gallery-v2/.venv312/bin/python`（langgraph 1.3.3）  
环境：无外部 API Key；三案均为纯规则 / LangGraph 本地执行。

工作目录：

```bash
cd /Volumes/个人资料/2026/开发项目/一次性应用/langchain-gallery-v2
```

---

## 1. `send-map-reduce`

| 项 | 值 |
|---|---|
| 命令 | `.venv312/bin/python examples/send_map_reduce.py` |
| 退出码 | `0` |
| 输出摘要 | `jokes_len=3`；三条查表笑话；`best_joke=猫为什么上网？因为抓包。` |
| verification | **local** |
| 实现约束 | `Send` 动态 fan-out + `Annotated[list, operator.add]` reducer；无 `RunnableParallel` |

---

## 2. `command-route-update`

| 项 | 值 |
|---|---|
| 命令 | `.venv312/bin/python examples/command_route_update.py` |
| 退出码 | `0` |
| 输出摘要 | `urgent\|P0\|已加急` / `normal\|P2\|已入队` |
| verification | **local** |
| 实现约束 | `Command(update=..., goto=...)`；classify 未挂 `add_conditional_edges` |

---

## 3. `loop-until-pass`

| 项 | 值 |
|---|---|
| 命令 | `.venv312/bin/python examples/loop_until_pass.py` |
| 退出码 | `0` |
| 输出摘要 | `draft=草稿1草稿2完成`；`attempts=3`；`passed=True`；`critique=pass` |
| verification | **local** |
| 实现约束 | 条件边回环 + `MAX_ATTEMPTS=4` 硬停；规则质量门（含「完成」且长度≥8） |

---

## 汇总

| 案例 ID | status |
|---|---|
| send-map-reduce | local |
| command-route-update | local |
| loop-until-pass | local |
