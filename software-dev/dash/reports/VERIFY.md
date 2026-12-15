# VERIFY：dash Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：dash 4.5.2 + plotly；验证：Flask test_client + 回调纯函数 + callback_map
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 说明：全部标记为 `local`（本机实跑有意义断言）；未做浏览器目视回归。

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| callback-input-output | local | 0 |
| callback-with-state | local | 0 |
| dash-table-basic | local | 0 |
| external-stylesheet | local | 0 |
| graph-figure | local | 0 |
| layout-html-dcc | local | 0 |
| multi-output-callback | local | 0 |
| pattern-matching-callback | local | 0 |

## callback-input-output

- 状态：`local`
- 方法：纯函数 + callback 注册 + GET /
- 命令：`python3 examples/callback_input_output.py`
- 退出码：0
- 完整输出：`reports/logs/callback_input_output.log`

```text
同步：世界
status 200
PASS
```

## callback-with-state

- 状态：`local`
- 方法：State 组合纯函数 + GET /
- 命令：`python3 examples/callback_with_state.py`
- 退出码：0
- 完整输出：`reports/logs/callback_with_state.log`

```text
clicks=2; text=ok
PASS
```

## dash-table-basic

- 状态：`local`
- 方法：DataTable layout + GET /
- 命令：`python3 examples/dash_table_basic.py`
- 退出码：0
- 完整输出：`reports/logs/dash_table_basic.log`

```text
[{'城市': '北京', '销量': 120}, {'城市': '上海', '销量': 95}]
PASS
```

## external-stylesheet

- 状态：`local`
- 方法：external_stylesheets 配置 + GET /
- 命令：`python3 examples/external_stylesheet.py`
- 退出码：0
- 完整输出：`reports/logs/external_stylesheet.log`

```text
['https://cdn.jsdelivr.net/npm/water.css@2/out/water.min.css']
PASS
```

## graph-figure

- 状态：`local`
- 方法：Plotly figure 断言 + GET /
- 命令：`python3 examples/graph_figure.py`
- 退出码：0
- 完整输出：`reports/logs/graph_figure.log`

```text
traces 1 points [3, 5, 4]
PASS
```

## layout-html-dcc

- 状态：`local`
- 方法：layout + GET / 200
- 命令：`python3 examples/layout_html_dcc.py`
- 退出码：0
- 完整输出：`reports/logs/layout_html_dcc.log`

```text
status 200
PASS
```

## multi-output-callback

- 状态：`local`
- 方法：多输出纯函数 + 注册
- 命令：`python3 examples/multi_output_callback.py`
- 退出码：0
- 完整输出：`reports/logs/multi_output_callback.log`

```text
城市：上海 上海 的详情面板
PASS
```

## pattern-matching-callback

- 状态：`local`
- 方法：ALL 回调注册 + GET /
- 命令：`python3 examples/pattern_matching_callback.py`
- 退出码：0
- 完整输出：`reports/logs/pattern_matching_callback.log`

```text
A | B
PASS
```

