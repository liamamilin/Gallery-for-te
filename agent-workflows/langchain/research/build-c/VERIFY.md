# Build C（文档提取）实跑验证

日期：2026-12-14  
环境：`langchain-gallery-v2/.venv312`（Python 3.12）  
模型：Ollama `qwen3.5:9b-mlx`（OpenAI 兼容 `http://127.0.0.1:11434/v1`）

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export OPENAI_BASE_URL=http://127.0.0.1:11434/v1
```

说明：`qwen3.5` 默认带 thinking；案例脚本为 ChatOpenAI 设置 `max_tokens=2048`，否则 completion 可能被 reasoning 占满导致空 content。`method="json_schema"` 本机可用但偏慢；同 schema 下 `function_calling` 通常更快。

---

## 1. `load-pdf-pages-local`

- **命令**：`python examples/load_pdf_pages_local.py`
- **退出码**：`0`
- **输出摘要**：
  ```text
  pages=2
  page=0 Return within 30 days with original receipt.
  page=1 Contact support@example.com for refund status.
  ```
- **verification**：`local`（纯 loader，无模型）

## 2. `basic-pydantic-extract`

- **命令**：`python examples/basic_pydantic_extract.py`
- **退出码**：`0`
- **输出摘要**：
  ```text
  {"name":"林沫","email":"lin@example.com","phone":null}
  ```
- **verification**：`local`

## 3. `classify-ticket-literal`

- **命令**：`python examples/classify_ticket_literal.py`
- **退出码**：`0`
- **输出摘要**：
  ```text
  {"label":"shipping","reason":"客户反馈包裹丢失，涉及物流运输追踪问题。"}
  ```
- **verification**：`local`

## 4. `summarize-fixed-bullets`

- **命令**：`python examples/summarize_fixed_bullets.py`
- **退出码**：`0`
- **输出摘要**：
  ```text
  - 讨论了发版窗口。
  - 讨论了回滚预案。
  - 讨论了值班表更新。
  ```
- **verification**：`local`

---

## 汇总

| 案例 ID | 退出码 | verification |
|---|---|---|
| `load-pdf-pages-local` | 0 | **local** |
| `basic-pydantic-extract` | 0 | **local** |
| `classify-ticket-literal` | 0 | **local** |
| `summarize-fixed-bullets` | 0 | **local** |

顺序实跑四例总耗时约 10 分钟（主要耗在 thinking + `json_schema`）。
