# VERIFY：PyMilvus Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（venv `.venv_gallery`）
- pymilvus：3.0.4
- milvus-lite：3.2.2
- 备注：Milvus Lite 本地 uri；pip install 'pymilvus[milvus_lite]'。
- 批量：`python scripts/verify_examples.py`

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| connect-milvus-lite | basic | local |
| create-collection-schema | basic | local |
| delete-by-ids | basic | local |
| drop-collection | basic | local |
| insert-vectors | basic | local |
| list-describe-collections | basic | local |
| query-filter-expr | standard | local |
| search-vectors | basic | local |

## 日志

各案例完整输出见 `reports/logs/<id>.log`。

