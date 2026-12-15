# VERIFY：Pillow Gallery

- 日期：2026-12-15
- pillow：11.3.0（本库实跑）
- 本地图像处理；无外网。
- 批量：`python scripts/verify_examples.py`（均 PASS）

| 案例 | 级别 | verification |
|---|---|---|
| apply-blur | basic | local |
| composite-overlay | basic | local |
| convert-to-jpeg | basic | local |
| create-solid-png | basic | local |
| crop-center | basic | local |
| draw-text-rect | basic | local |
| make-thumbnail | basic | local |
| resize-image | basic | local |
| rotate-expand | basic | local |

日志见 `reports/logs/`。
