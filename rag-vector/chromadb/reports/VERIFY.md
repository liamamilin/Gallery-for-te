# VERIFY：ChromaDB Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（venv `.venv_gallery`）
- chromadb：0.4.24
- numpy：1.26.4
- 备注：PersistentClient 用 /tmp 路径；HashEmbeddingFunction 避免下载默认模型。
- 批量：`python scripts/verify_examples.py`

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| add-documents | basic | local |
| create-get-collection | basic | local |
| delete-collection | basic | local |
| get-by-ids | basic | local |
| metadata-where-filter | basic | local |
| persistent-client-path | basic | local |
| query-similarity | basic | local |
| update-documents | standard | local |

## 日志

各案例完整输出见 `reports/logs/<id>.log`。

