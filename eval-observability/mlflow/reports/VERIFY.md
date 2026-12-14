# VERIFY：mlflow

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/mlflow`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| log-artifact-text | local | OK |
| log-dict-as-json-artifact | local | OK |
| nested-child-runs | local | OK |
| search-runs-by-metric | local | OK |
| sklearn-autolog-tiny | local | OK |
| start-run-log-params | local | OK |
| tags-and-end-run | local | OK |
| tracking-uri-file-store | local | OK |

## 构建

```text
python3 scripts/build_content.py
```

