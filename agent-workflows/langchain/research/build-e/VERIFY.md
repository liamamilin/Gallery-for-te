# Build E 验证记录（数据 / 多模态）

日期：2026-12-14  
环境：`.venv312`（langchain 1.6.0），本机 Ollama `127.0.0.1:11434`

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
```

---

## 1. `sqlite-fixed-query`

| 项 | 值 |
|---|---|
| 命令 | `python examples/sqlite_fixed_query.py` |
| 退出码 | `0` |
| 输出摘要 | `[('A17',)]` |
| verification | **local** |

无模型；fixtures：`fixtures/sqlite-fixed-query/seed.sql`。

---

## 2. `sqlite-order-tool`

| 项 | 值 |
|---|---|
| 命令 | `python examples/sqlite_order_tool.py` |
| 退出码 | `0` |
| 输出摘要 | `[(1, 'coffee', 2)]` |
| verification | **local** |

无模型；`find_orders.invoke({"sku":"coffee"})`；fixtures：`fixtures/sqlite-order-tool/seed.sql`。

---

## 3. `nl-filter-sql`

| 项 | 值 |
|---|---|
| 命令 | `python examples/nl_filter_sql.py` |
| 模型 | `qwen3.5:9b-mlx` |
| 退出码 | `0` |
| 输出摘要 | `{'filter': {'status': 'sent'}, 'rows': [('B23',)]}` |
| verification | **local** |

本地 9B `with_structured_output(OrderFilter)` → 参数化 SQL。运行约 27s。

---

## 4. `describe-image-standard`

| 项 | 值 |
|---|---|
| 命令 | `OPENAI_VISION_MODEL=qwen3-vl:8b-instruct-q4_K_M python examples/describe_image_standard.py` |
| 模型 | `qwen3-vl:8b-instruct-q4_K_M` |
| 退出码 | `0` |
| 输出摘要 | `{'vision_model': 'qwen3-vl:8b-instruct-q4_K_M', 'description': '这张图片显示的是一个纯红色的背景，四周有黑色的边框。'}` |
| verification | **local** |

标准 `create_image_block(base64=..., mime_type="image/png")` + `HumanMessage(content_blocks=...)`。  
样例图：`fixtures/describe-image-standard/sample-product.png`。  
注：并行建设时 Ollama 上若已常驻大聊天模型，视觉首次加载可能排队数十秒；实跑成功后以本记录为准。

---

## 汇总

| id | status |
|---|---|
| sqlite-fixed-query | local |
| sqlite-order-tool | local |
| nl-filter-sql | local |
| describe-image-standard | local |
