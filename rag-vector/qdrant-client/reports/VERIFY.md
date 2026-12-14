# VERIFY：Qdrant Client Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（venv `.venv_gallery`）
- qdrant-client：1.20.1
- 备注：默认 QdrantClient(':memory:')；1.20+ 用 query_points 替代 search。
- 批量：`python scripts/verify_examples.py`

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| collection-info-list | basic | local |
| delete-points-by-id | basic | local |
| filter-by-payload | basic | local |
| memory-client-create | basic | local |
| scroll-with-payload | standard | local |
| search-similarity | basic | local |
| update-payload-fields | standard | local |
| upsert-points | basic | local |

## 日志

各案例完整输出见 `reports/logs/<id>.log`。

