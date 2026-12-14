# VERIFY：langfuse

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/langfuse`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| create-trace-span | mock | OK |
| env-resolve-mode | mock | OK |
| event-and-metadata | mock | OK |
| flush-shutdown | mock | OK |
| log-generation | mock | OK |
| nested-spans-mock | mock | OK |
| observe-decorator-or-mock | mock | OK |
| score-trace | mock | OK |

## 构建

```text
python3 scripts/build_content.py
```

