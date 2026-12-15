# VERIFY：socket

## 环境

- 日期：2026-12-15
- venv：`/tmp/gallery-batch-venvs/socket`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| af-unix-stream | local | OK |
| bind-ephemeral-port | local | OK |
| create-connection-http-head | external | SKIP（离线无外网） |
| getaddrinfo-localhost | local | OK |
| so-reuseaddr-option | local | OK |
| socket-settimeout | local | OK |
| tcp-echo-localhost | local | OK |
| udp-echo-localhost | local | OK |

## 结果计数

- 退出码 0：7
- SKIP 日志：1
- 失败：0
- build_content exit：0

## 构建

```text
wrote /Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/infra-ops/socket/site/public/content/bundle.json (8 cases, local=8)
```
