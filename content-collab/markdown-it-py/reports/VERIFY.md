# VERIFY：markdown-it-py Gallery

- 日期：2026-12-15
- markdown-it-py：3.0.0（本库）
- 纯文本转换；linkify 需额外依赖。
- 批量：`python scripts/verify_examples.py`（均 PASS）

| 案例 | 级别 | verification |
|---|---|---|
| disable-emphasis | basic | local |
| enable-linkify | standard | local |
| extract-headings | basic | local |
| fence-code-block | basic | local |
| inline-render | basic | local |
| parse-tokens | basic | local |
| render-basic-html | basic | local |
| render-gfm-table | basic | local |
| render-to-file | basic | local |

日志见 `reports/logs/`。
