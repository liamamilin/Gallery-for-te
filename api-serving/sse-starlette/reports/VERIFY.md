# VERIFY：sse-starlette

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/sse-starlette`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| error-event-midstream | local | OK |
| hello-event-stream | local | OK |
| httpx-stream-consume | local | OK |
| json-data-events | local | OK |
| named-events | local | OK |
| ping-keepalive | local | OK |
| server-sent-event-encode | local | OK |
| token-chunk-stream | local | OK |

## 构建

```text
python3 scripts/build_content.py
```

