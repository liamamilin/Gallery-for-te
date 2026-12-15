# VERIFY：openpyxl Gallery

- 日期：2026-12-15
- openpyxl：3.1.5（本库）
- Excel OOXML；公式不在库内计算。
- 批量：`python scripts/verify_examples.py`（均 PASS）

| 案例 | 级别 | verification |
|---|---|---|
| add-bar-chart | standard | local |
| apply-cell-styles | basic | local |
| create-workbook | basic | local |
| freeze-panes | basic | local |
| merge-cells | basic | local |
| multi-worksheets | basic | local |
| read-cells | basic | local |
| row-col-dimensions | basic | local |
| write-formula | basic | local |

日志见 `reports/logs/`。
