# Build W2-BE — 运行验证记录

- 日期：2026-12-14
- Python：`langchain-gallery-v2/.venv312/bin/python`
- 模型：Ollama `qwen3.5:9b-mlx`（OpenAI 兼容 `http://127.0.0.1:11434/v1`）；`load-csv-rows` 无模型
- 工作目录：仓库根 `langchain-gallery-v2/`
- 建设范围：`sql-agent-chinook`、`agentic-rag-retrieve-tool`、`load-csv-rows`

---

## sql-agent-chinook

- **命令**：`.venv312/bin/python examples/sql_agent_chinook.py`
- **退出码**：`0`
- **耗时**：约 30s（`real 29.66`）
- **输出摘要**：
  ```text
  === question ===
  How many albums does AC/DC have?
  === tools_used ===
  sql_db_list_tables, sql_db_schema, sql_db_query
  === answer ===
  AC/DC has 2 albums.
  ```
- **判定**：三件套工具均被调用；答案数字与种子库一致（AC/DC → 2 albums）。
- **verification.status**：`local`

---

## agentic-rag-retrieve-tool

- **命令**：`.venv312/bin/python examples/agentic_rag_retrieve_tool.py`
- **退出码**：`0`
- **耗时**：约 25s（`real 24.94`）
- **输出摘要**：
  ```text
  === knowledge ===
  question: How many days do I have to return an unused item?
  retrieve_called: True
  answer: You have **30 days** to return an unused item from the date of delivery.
  === chitchat ===
  question: Hi, how are you today?
  retrieve_called: False
  answer: I'm doing well, thank you! How about you?
  ```
- **判定**：知识问题触发 BM25 `retrieve` 且答出 30 days；闲聊未调用工具。
- **verification.status**：`local`

---

## load-csv-rows

- **命令**：`.venv312/bin/python examples/load_csv_rows.py`
- **退出码**：`0`
- **耗时**：约 1s
- **输出摘要**：
  ```text
  rows=4
  first row=0 sku=A17 category=beverage content=sku: A17 | name: House Blend Coffee | category: beverage | price: 12.5
  ```
- **判定**：4 行 Document；首行 metadata 含 sku/category；无模型。
- **verification.status**：`local`

---

## 汇总

| id | status | exit |
|---|---|---|
| `sql-agent-chinook` | local | 0 |
| `agentic-rag-retrieve-tool` | local | 0 |
| `load-csv-rows` | local | 0 |
