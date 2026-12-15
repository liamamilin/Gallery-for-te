# VERIFY：celery

## 环境

- 日期：2026-12-15
- 模式：formal
- venv：`/tmp/gallery-batch-venvs/celery`
- 日志：`reports/logs/*.log`
- broker：本机 Redis 不可达 → delay 案例诚实 SKIP

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| celery-import-probe | local | OK |
| celery-app-structure | local | OK |
| task-decorator-signature | local | OK |
| task-local-call | local | OK |
| bind-task-self-request | local | OK |
| canvas-signature-structure | local | OK（无 apply_async） |
| conf-keys-inspection | local | OK（含 result_backend） |
| include-modules-pattern | local | OK |
| eager-mode-note | local | OK（注明 ≠ broker 验证） |
| delay-requires-broker-skip | unverified | Redis 不可达，exit 0 SKIP |

## 构建

```text
python3 scripts/build_content.py
# wrote .../bundle.json (10 cases, local=9)
```
