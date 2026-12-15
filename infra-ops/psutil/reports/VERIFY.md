# VERIFY：psutil

## 环境

- 日期：2026-12-15
- venv：`/tmp/gallery-batch-venvs/psutil`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| boot-time-epoch | local | OK |
| cpu-percent-sample | local | OK |
| disk-io-counters | local | OK |
| disk-usage-root | local | OK |
| net-io-counters | local | OK |
| process-iter-top | local | OK |
| process-self-rss | local | OK |
| virtual-memory-snapshot | local | OK |

## 结果计数

- 退出码 0：8
- SKIP 日志：0
- 失败：0
- build_content exit：0

## 构建

```text
wrote /Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/infra-ops/psutil/site/public/content/bundle.json (8 cases, local=8)
```
