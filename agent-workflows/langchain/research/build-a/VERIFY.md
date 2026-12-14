# Build A — 运行验证记录

- 日期：2026-12-14
- Python：`langchain-gallery-v2/.venv312/bin/python`
- 模型：Ollama `qwen3.5:9b-mlx`（OpenAI 兼容 `http://127.0.0.1:11434/v1`）
- 工作目录：仓库根 `langchain-gallery-v2/`

---

## first-create-agent

- **命令**：`.venv312/bin/python examples/first_create_agent.py`
- **退出码**：`0`
- **耗时**：约 73s
- **输出摘要**：
  ```text
  你好呀！很高兴遇见你，我是你的智能助手。无论是查询资料、撰写文案，还是解答生活中的疑问，我都乐意为你提供支持。
  ```
- **verification.status**：`local`

---

## weather-tool-agent

- **命令**：`.venv312/bin/python examples/weather_tool_agent.py`
- **退出码**：`0`
- **耗时**：约 268s
- **输出摘要**：
  ```text
  旧金山的天气总是晴朗的！
  ```
- **判定**：最终回答体现工具事实（`It's always sunny in San Francisco!` → 中文晴朗）。
- **verification.status**：`local`

---

## multi-tool-agent

- **命令**：`.venv312/bin/python examples/multi_tool_agent.py`
- **退出码**：`0`
- **耗时**：约 197s
- **输出摘要**：
  ```text
  === order ===
  订单 A100 的状态是已发货。
  === weather ===
  东京总是晴天！ ☀️
  ```
- **判定**：订单路径命中 `shipped`；天气路径命中 sunny/晴天。
- **verification.status**：`local`

---

## agent-multi-turn-memory

- **命令**：`.venv312/bin/python examples/agent_multi_turn_memory.py`
- **退出码**：`0`
- **耗时**：约 420s
- **输出摘要**：
  ```text
  === same thread ===
  你是林沫！我已经记住啦。有什么可以帮到你的吗？
  === other thread ===
  您好！很高兴见到您。不过由于这是我们刚刚开始对话，我还不了解您的名字呢。欢迎您随时告诉我您的名字，我会牢牢记住的！😊
  ```
- **判定**：同 `thread_id` 第二轮叫出「林沫」；不同 thread 无该记忆。
- **verification.status**：`local`

---

## 汇总

| id | status | exit |
|---|---|---|
| `first-create-agent` | local | 0 |
| `weather-tool-agent` | local | 0 |
| `multi-tool-agent` | local | 0 |
| `agent-multi-turn-memory` | local | 0 |
