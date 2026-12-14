# VERIFY：ray

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/ray`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| actor-counter | local | OK |
| cancel-pending-task | local | OK |
| object-put-get | local | OK |
| parallel-map-tasks | local | OK |
| ray-init-local | local | OK |
| remote-task-square | local | OK |
| task-num-cpus-hint | local | OK |
| wait-first-ready | local | OK |

## 构建

```text
python3 scripts/build_content.py
```

