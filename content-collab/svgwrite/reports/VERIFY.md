# VERIFY：svgwrite Gallery

- 日期：2026-12-15
- svgwrite：1.4.3（本库）
- 纯矢量写出；无外网。
- 批量：`python scripts/verify_examples.py`（均 PASS）

| 案例 | 级别 | verification |
|---|---|---|
| add-text | basic | local |
| apply-transform | basic | local |
| draw-circle | basic | local |
| draw-line-polyline | basic | local |
| draw-path | basic | local |
| draw-rect | basic | local |
| group-elements | basic | local |
| linear-gradient | basic | local |
| save-and-validate | basic | local |

日志见 `reports/logs/`。
