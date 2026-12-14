# VERIFY：ragas

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/ragas`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| batch-nonllm-scores | local | OK |
| evaluation-dataset-from-list | local | OK |
| exact-match-score | local | OK |
| faithfulness-requires-llm | external | OK |
| import-probe | local | OK |
| nonllm-string-similarity | local | OK |
| single-turn-sample-build | local | OK |
| string-presence-score | local | OK |

## 构建

```text
python3 scripts/build_content.py
```

