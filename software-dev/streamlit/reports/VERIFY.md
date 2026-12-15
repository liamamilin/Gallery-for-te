# VERIFY：streamlit Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：streamlit 1.65.0 + pandas；验证：`streamlit.testing.v1.AppTest`
- 批量：`python3 scripts/verify_examples.py` → **10/10 passed**
- 说明：全部标记为 `local`（本机实跑有意义断言）；未做浏览器目视回归。

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| cache-data | local | 0 |
| columns-layout | local | 0 |
| dataframe-display | local | 0 |
| file-uploader-mock | local | 0 |
| form-submit | local | 0 |
| line-chart | local | 0 |
| sidebar-controls | local | 0 |
| slider-session-state | local | 0 |
| tabs-panels | local | 0 |
| title-write | local | 0 |

## cache-data

- 状态：`local`
- 方法：AppTest + number_input
- 命令：`python3 examples/cache_data.py`
- 退出码：0
- 完整输出：`reports/logs/cache_data.log`

```text
ok cache_data
PASS

```

## columns-layout

- 状态：`local`
- 方法：AppTest + metric
- 命令：`python3 examples/columns_layout.py`
- 退出码：0
- 完整输出：`reports/logs/columns_layout.log`

```text
1200 3.2%
PASS

```

## dataframe-display

- 状态：`local`
- 方法：AppTest + dataframe
- 命令：`python3 examples/dataframe_display.py`
- 退出码：0
- 完整输出：`reports/logs/dataframe_display.log`

```text
rows 2
PASS

2026-12-15 13:30:17.639 Please replace `use_container_width` with `width`.

`use_container_width` will be removed after 2025-12-31.

For `use_container_width=True`, use `width='stretch'`. For `use_container_width=False`, use `width='content'`.
```

## file-uploader-mock

- 状态：`local`
- 方法：AppTest set_value 注入 CSV
- 命令：`python3 examples/file_uploader_mock.py`
- 退出码：0
- 完整输出：`reports/logs/file_uploader_mock.log`

```text
upload ok
PASS

```

## form-submit

- 状态：`local`
- 方法：AppTest 填表 click
- 命令：`python3 examples/form_submit.py`
- 退出码：0
- 完整输出：`reports/logs/form_submit.log`

```text
Lin: 90
PASS

```

## line-chart

- 状态：`local`
- 方法：AppTest 无异常
- 命令：`python3 examples/line_chart.py`
- 退出码：0
- 完整输出：`reports/logs/line_chart.log`

```text
chart ok
PASS

```

## sidebar-controls

- 状态：`local`
- 方法：AppTest selectbox
- 命令：`python3 examples/sidebar_controls.py`
- 退出码：0
- 完整输出：`reports/logs/sidebar_controls.log`

```text
明细
PASS

```

## slider-session-state

- 状态：`local`
- 方法：AppTest slider + session_state
- 命令：`python3 examples/slider_session_state.py`
- 退出码：0
- 完整输出：`reports/logs/slider_session_state.log`

```text
factor 3
PASS

```

## tabs-panels

- 状态：`local`
- 方法：AppTest 构建 tabs
- 命令：`python3 examples/tabs_panels.py`
- 退出码：0
- 完整输出：`reports/logs/tabs_panels.log`

```text
tabs ok
PASS

```

## title-write

- 状态：`local`
- 方法：AppTest 断言 title
- 命令：`python3 examples/title_write.py`
- 退出码：0
- 完整输出：`reports/logs/title_write.log`

```text
演示标题
PASS

```

