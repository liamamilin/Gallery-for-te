# VERIFY：prefect

## 环境

- 日期：2026-12-15
- 模式：formal
- venv：`/tmp/gallery-batch-venvs/prefect`
- 依赖钉扎：`fastapi>=0.111,<0.116`（规避 Body min_items 与 Prefect 3.8 冲突）
- 日志：`reports/logs/*.log`
- 本地 flow：`prefect_test_harness`（不伪造成功 Cloud/server）

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| prefect-import-probe | local | OK |
| flow-task-decorator-structure | local | OK |
| local-flow-run | local | OK（test harness） |
| task-retries-param | local | OK |
| state-types-import | local | OK |
| task-map-api-shape | local | OK |
| get-run-logger-structure | local | OK（test harness） |
| deployments-api-shape | local | OK（仅属性） |
| deploy-serve-notes | unverified | 不启 serve/deploy |

## 构建

```text
python3 scripts/build_content.py
# wrote .../bundle.json (9 cases, local=8)
```
