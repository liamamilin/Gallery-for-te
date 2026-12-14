# Build W2-A — 运行验证记录

- 日期：2026-12-14
- Python：`langchain-gallery-v2/.venv312/bin/python`
- 模型：Ollama `qwen3.5:9b-mlx`（OpenAI 兼容 `http://127.0.0.1:11434/v1`）
- 工作目录：仓库根 `langchain-gallery-v2/`
- 建设范围：`agent-structured-ticket`、`agent-hitl-refund`、`agent-sqlite-orders`

---

## agent-structured-ticket

- **命令**：`.venv312/bin/python examples/agent_structured_ticket.py`
- **退出码**：`0`
- **耗时**：约 13s
- **输出摘要**：
  ```text
  TicketResult(order_id='A100', status='shipped', summary='订单商品为咖啡，数量为2，状态已发货。')
  {"order_id":"A100","status":"shipped","summary":"订单商品为咖啡，数量为2，状态已发货。"}
  ```
- **判定**：`structured_response` 为 `TicketResult`；`order_id=A100`、`status=shipped`。
- **verification.status**：`local`

---

## agent-hitl-refund

- **命令**：`.venv312/bin/python examples/agent_hitl_refund.py`
- **退出码**：`0`
- **耗时**：约 9s
- **输出摘要**：
  ```text
  paused_payload {'action_requests': [{'name': 'refund', 'args': {'order_id': 'A100', 'amount': 500}, ...}], 'review_configs': [{'action_name': 'refund', 'allowed_decisions': ['approve', 'reject']}]}
  refunds_before_approve []
  refunds_after_approve [{'order_id': 'A100', 'amount': 500}]
  final 退款已成功，订单 A100 已退款金额为 500 元。...
  ```
- **判定**：`HumanInTheLoopMiddleware` 在工具执行前中断；approve 后副作用写入；最终中文答复确认退款。
- **verification.status**：`local`

---

## agent-sqlite-orders

- **命令**：`.venv312/bin/python examples/agent_sqlite_orders.py`
- **退出码**：`0`
- **耗时**：约 15s
- **输出摘要**：
  ```text
  林沫共有两个订单：
  - **order_id: A100**，状态：**shipped**（已发货）
  - **order_id: A102**，状态：**delivered**（已送达）
  ```
- **判定**：命中种子库林沫两单；`A100/shipped` 与 `A102/delivered` 均出现。
- **备注**：首次因 SQLite 默认同线程限制失败，已改为 `check_same_thread=False` 后通过。
- **verification.status**：`local`

---

## 汇总

| id | status | exit |
|---|---|---|
| `agent-structured-ticket` | local | 0 |
| `agent-hitl-refund` | local | 0 |
| `agent-sqlite-orders` | local | 0 |
