# VERIFY：moviepy Gallery

- 日期：2026-12-15
- moviepy：2.1.2 / PyPI 2.2.1（formal/analysis）
- 禁止 e2e write_videofile 编码；仅 API/表面与内存对象检查。
- 批量：`python scripts/verify_examples.py`（均 PASS）

| 案例 | 级别 | verification |
|---|---|---|
| audio-api-surface | basic | analysis |
| colorclip-construct | basic | formal |
| concatenate-plan | basic | formal |
| imageclip-from-png | basic | formal |
| overlay-composite | standard | formal |
| resize-clip | basic | formal |
| subclip-duration | basic | formal |
| textclip-api-surface | basic | analysis |
| write-videofile-surface | standard | analysis |

日志见 `reports/logs/`。
