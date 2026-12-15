# VERIFY：reportlab Gallery

- 日期：2026-12-15
- reportlab：4.2.5（本库）
- 本地生成 PDF；中文需自备字体。
- 批量：`python scripts/verify_examples.py`（均 PASS）

| 案例 | 级别 | verification |
|---|---|---|
| canvas-hello-pdf | basic | local |
| canvas-line-rect | basic | local |
| canvas-multipage | basic | local |
| embed-image | basic | local |
| platypus-doc | basic | local |
| platypus-paragraph | basic | local |
| platypus-table | basic | local |
| register-font-name | basic | local |
| set-pagesize | basic | local |

日志见 `reports/logs/`。
