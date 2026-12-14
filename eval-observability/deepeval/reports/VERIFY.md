# VERIFY：deepeval

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/deepeval`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| answer-relevancy-requires-llm | external | OK |
| assert-test-custom-metric | local | OK |
| build-llm-test-case | local | OK |
| custom-keyword-metric | local | OK |
| evaluate-batch-custom | local | OK |
| failing-assert-demo | local | OK |
| geval-requires-llm | external | OK |
| import-probe | local | OK |

## 构建

```text
python3 scripts/build_content.py
```

