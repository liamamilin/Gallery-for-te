# VERIFY：graphviz

## 环境

- 日期：2026-12-15
- 模式：local_preferred
- venv：`/tmp/gallery-batch-venvs/graphviz`（graphviz 0.21）
- 系统：`/opt/homebrew/bin/dot`（Graphviz 16.1.2）
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| digraph-nodes-edges | local | OK |
| node-edge-attributes | local | OK |
| rankdir-lr-layout | local | OK |
| subgraph-cluster | local | OK |
| render-svg-file | local | OK → fixtures/out |
| render-png-file | local | OK → fixtures/out |
| source-from-dot-string | local | OK |
| html-like-labels | local | OK |
| pipe-dot-bytes | local | OK |
| layout-attrs-unflatten | local | OK |

## 构建

```text
python3 scripts/build_content.py
# wrote site/public/content/bundle.json (10 cases, local=10)
```
