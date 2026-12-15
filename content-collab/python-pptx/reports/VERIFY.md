# VERIFY：python-pptx Gallery

- 日期：2026-12-15
- python-pptx：1.0.2（本库）
- PowerPoint OOXML 读写；无外网。
- 批量：`python scripts/verify_examples.py`（均 PASS）

| 案例 | 级别 | verification |
|---|---|---|
| add-barchart | standard | local |
| add-blank-slide | basic | local |
| add-rectangle-shape | basic | local |
| add-table-slide | basic | local |
| add-textbox | basic | local |
| create-blank-pptx | basic | local |
| insert-picture | basic | local |
| open-existing-pptx | basic | local |
| speaker-notes | basic | local |
| title-placeholder-text | basic | local |

日志见 `reports/logs/`。
