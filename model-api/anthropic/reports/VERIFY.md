# VERIFY：anthropic

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/anthropic`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| client-env-resolve | mock | OK |
| json-in-text-response | mock | OK |
| messages-create-basic | mock | OK |
| messages-stream-text | mock | OK |
| system-prompt-message | mock | OK |
| tool-use-weather | mock | OK |
| usage-tokens | mock | OK |
| vision-local-image | mock | OK |

## 构建

```text
python3 scripts/build_content.py
```

