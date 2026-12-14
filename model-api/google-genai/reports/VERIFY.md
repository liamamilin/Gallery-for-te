# VERIFY：google-genai

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/google-genai`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| client-env-resolve | mock | OK |
| function-call-weather | mock | OK |
| generate-content-basic | mock | OK |
| generate-content-stream | mock | OK |
| image-bytes-describe | mock | OK |
| json-mime-response | mock | OK |
| system-instruction-config | mock | OK |
| temperature-config | mock | OK |

## 构建

```text
python3 scripts/build_content.py
```

