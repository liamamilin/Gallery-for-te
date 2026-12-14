# Build F — 通用操作 验证记录

建设组：F（common）  
验证日：2026-12-14  
Python：`langchain-gallery-v2/.venv312`  
模型：`qwen3.5:9b-mlx`（Ollama OpenAI 兼容）

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export OPENAI_EMBED_MODEL=bge-m3:latest
export CHAT_TIMEOUT=180
```

说明：示例对本地思考模型传入 `extra_body={"think": False}`，避免思考阶段拖垮冒烟超时。

---

## 1. `init-chat-model-timeout`

- **命令**：`python examples/init_chat_model_timeout.py`
- **退出码**：`0`
- **输出摘要**：
  ```
  model=qwen3.5:9b-mlx timeout=180.0s
  Q: 用中文一句话说明什么是 SQLite。
  A: SQLite 是一款开源的、轻量级的嵌入式关系型数据库管理系统，数据存储在单个文件中且无需独立的服务器进程。
  ```
- **verification**：`local`

## 2. `stream-chat-tokens-gather`

- **命令**：`python examples/stream_chat_tokens_gather.py`
- **退出码**：`0`
- **输出摘要**：
  ```
  model=qwen3.5:9b-mlx timeout=180.0s
  stream: 可观测性让系统状态变为清晰可见且可控。
  empty_chunks=7055
  gathered: 可观测性让系统状态变为清晰可见且可控。
  ```
- **verification**：`local`

## 3. `model-fallback-on-timeout`

- **命令**：`python examples/model_fallback_on_timeout.py`
- **退出码**：`0`
- **输出摘要**：
  ```
  model_backup=qwen3.5:9b-mlx timeout=180.0s
  Q: 什么是超时回退？
  A: [fallback] 服务调用超时无响应，自动降级保障系统可用性。
  ```
- **verification**：`local`

## 4. `trim-then-ask`

- **命令**：`python examples/trim_then_ask.py`
- **退出码**：`0`
- **输出摘要**：
  ```
  model=qwen3.5:9b-mlx timeout=180.0s
  before_count=8 types=['system', 'human', 'ai', 'human', 'ai', 'human', 'ai', 'human']
  after_count=4 types=['system', 'human', 'ai', 'human']
  A: 我们刚才最后讨论的硬件是磁盘。
  ```
- **verification**：`local`

---

## 汇总

| id | status | exit |
|---|---|---|
| init-chat-model-timeout | local | 0 |
| stream-chat-tokens-gather | local | 0 |
| model-fallback-on-timeout | local | 0 |
| trim-then-ask | local | 0 |

原始终端捕获：`research/build-f/run-log.txt`
