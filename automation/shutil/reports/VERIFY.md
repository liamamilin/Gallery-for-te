# VERIFY：shutil

## 环境

- 日期：2026-12-15
- 模式：local_preferred
- venv：`/tmp/gallery-batch-venvs/shutil`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| copy2-preserve-meta | local | OK |
| copytree-with-ignore | local | OK（含 ignore_patterns） |
| disk-usage-shutil | local | OK |
| make-archive-zip | local | OK |
| move-rename-path | local | OK |
| rmtree-directory | local | OK |
| unpack-archive-zip | local | OK |
| which-python | local | OK |

## 构建

```text
python3 scripts/build_content.py
# wrote .../bundle.json (8 cases, local=8)
```
