# VERIFY：LlamaIndex Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（venv `.venv_gallery`）
- llama-index-core：0.14.25
- 备注：默认 MockEmbedding/MockLLM，诚实演示管线，不冒充真实 LLM 语义。
- 批量：`python scripts/verify_examples.py`

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| chat-engine-light | standard | local |
| directory-reader-txt | basic | local |
| load-documents-simple | basic | local |
| persist-reload-index | standard | local |
| query-engine-basic | basic | local |
| retriever-topk | basic | local |
| settings-mock-embedding | basic | local |
| vector-store-index-build | basic | local |

## 日志

各案例完整输出见 `reports/logs/<id>.log`。

