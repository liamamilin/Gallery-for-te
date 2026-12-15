# VERIFY：apscheduler

## 环境

- 日期：2026-12-15
- 模式：local_preferred
- venv：`/tmp/gallery-batch-venvs/apscheduler`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| background-scheduler-start | local | OK |
| add-date-job | local | OK |
| add-interval-job | local | OK |
| add-cron-job | local | OK |
| list-remove-jobs | local | OK |
| pause-resume-job | local | OK |
| memory-jobstore | local | OK |
| misfire-grace-time | local | OK |
| shutdown-wait | local | OK |

## 构建

```text
python3 scripts/build_content.py
# wrote .../bundle.json (9 cases, local=9)
```
