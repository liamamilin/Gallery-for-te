# VERIFY：docker

## 环境

- 日期：2026-12-15
- venv：`/tmp/gallery-batch-venvs/docker`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| apiclient-vs-dockerclient | local | 本机实跑通过 |
| container-model-attrs-doc | local | 本机实跑通过 |
| daemon-ping-or-skip | unverified | SKIP/daemon 未验证 |
| docker-import-probe | local | 本机实跑通过 |
| from-env-client-shape | local | 本机实跑通过（无 daemon 亦可） |
| inspect-containers-run-signature | local | 本机实跑通过（无 daemon 亦可） |
| list-containers-or-skip | unverified | SKIP/daemon 未验证 |
| types-overview-errors | local | 本机实跑通过 |

## 结果计数

- local：6
- unverified：2（daemon 依赖诚实 SKIP，不伪造成功）

## 构建

```text
见下方 build_content 输出
```
