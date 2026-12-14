# VERIFY：opentelemetry

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/opentelemetry`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| baggage-attach-context | local | OK |
| counter-metric-console | local | OK |
| histogram-latency-metric | local | OK |
| http-client-manual-span | local | OK |
| llm-ish-completion-span | local | OK |
| nested-parent-child-spans | local | OK |
| provider-console-setup | local | OK |
| span-attributes-and-events | local | OK |

## 构建

```text
python3 scripts/build_content.py
```

