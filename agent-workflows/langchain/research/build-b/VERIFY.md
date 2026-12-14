# Build B（RAG）实跑验证

日期：2026-12-14  
Python：`langchain-gallery-v2/.venv312`（langchain 1.6.0）  
环境：

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export OPENAI_EMBED_MODEL=bge-m3:latest
export OPENAI_BASE_URL=http://127.0.0.1:11434/v1
cd /Volumes/个人资料/2026/开发项目/一次性应用/langchain-gallery-v2
```

---

## 1. `bm25-keyword-hit` — **local**

- 命令：`.venv312/bin/python examples/bm25_keyword_hit.py`
- 退出码：`0`
- 输出摘要：

```text
ERR-4021 ERR-4021 Payment declined by the issuing bank. Ask the customer to retry with another card.
```

- 说明：无聊天/embedding；纯 BM25 关键词命中。
- 产物：`examples/bm25_keyword_hit.py`、`content/cases/bm25-keyword-hit.json`、`fixtures/bm25-keyword-hit/`

---

## 2. `hybrid-bm25-vector-rrf` — **local**

- 命令：`.venv312/bin/python examples/hybrid_bm25_vector_rrf.py`
- 退出码：`0`
- 输出摘要：

```text
=== bm25 ===
['err-4021', 'unrelated', 'tracking-para']
=== vector ===
['err-4021', 'err-2209', 'returns-para']
=== rrf_top ===
- err-4021: Support ticket ERR-4021 means the payment was declined by the issuing bank.
- err-2209: Coupon ERR-2209 means the promotional code was already redeemed.
- unrelated: Warehouse staff rotate barcode scanners every Monday morning for maintenance.
```

- 说明：双路召回 + 手写 RRF；融合 top-1 正确为 `err-4021`。仅需本地 embedding，无聊天模型。
- 产物：`examples/hybrid_bm25_vector_rrf.py`、`content/cases/hybrid-bm25-vector-rrf.json`、`fixtures/hybrid-bm25-vector-rrf/`

---

## 3. `basic-vector-rag` — **local**

- 命令：`.venv312/bin/python examples/basic_vector_rag.py`
- 退出码：`0`
- 输出摘要：

```text
=== retrieved ===
- c3 (returns.md): '# Returns Policy\n\nCustomers may return unused items within 30 days of delivery....'
- c1 (refund.md): 'Refunds are issued to the original payment method...'
- c0 (refund.md): '# Refund Policy'
=== answer ===
30 days of delivery.
```

- 说明：加载 fixtures Markdown → 切分 → bge-m3 → InMemoryVectorStore → qwen3.5:9b-mlx 作答。本地 9B 推理较慢（思考模型），脚本已设 `extra_body={"think": False}` 与 `timeout=300`。
- 产物：`examples/basic_vector_rag.py`、`content/cases/basic-vector-rag.json`、`fixtures/basic-vector-rag/`

---

## 4. `rag-answer-citations` — **local**

- 命令：`.venv312/bin/python examples/rag_answer_citations.py`
- 退出码：`0`
- 输出摘要：

```text
=== retrieved_ids ===
['ret', 'war']
=== answer ===
{"answer":"within 30 days of delivery","sources":["ret"]}
=== citation_check ===
ok: sources ⊆ retrieved
```

- 说明：向量检索 + JSON 作答 + `sources ⊆ retrieved` 校验。本地 qwen 对 `with_structured_output`（tool-calling）易长时间无响应，故改为纯 JSON + Pydantic 校验。
- 产物：`examples/rag_answer_citations.py`、`content/cases/rag-answer-citations.json`、`fixtures/rag-answer-citations/`

---

## 汇总

| id | domain/group | verification | exit |
|---|---|---|---|
| `basic-vector-rag` | rag / basic | local | 0 |
| `rag-answer-citations` | rag / basic | local | 0 |
| `bm25-keyword-hit` | rag / retrieve | local | 0 |
| `hybrid-bm25-vector-rrf` | rag / advanced | local | 0 |
