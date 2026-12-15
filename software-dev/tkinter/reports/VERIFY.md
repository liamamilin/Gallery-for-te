# VERIFY：tkinter Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：标准库 tkinter（Tk 8.5）
- 显示：macOS；案例 withdraw + update，无长 mainloop
- 批量：`python3 scripts/verify_examples.py` → **10/10 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| button-command | local | 0 |
| canvas-draw | local | 0 |
| entry-get-set | local | 0 |
| grid-pack-geometry | local | 0 |
| listbox-select | local | 0 |
| menu-basic | local | 0 |
| messagebox-info | local | 0 |
| stringvar-trace | local | 0 |
| toplevel-window | local | 0 |
| ttk-treeview | local | 0 |

## 说明

messagebox 案例默认 `api-only-skip-modal`（避免模态阻塞）；设 `TK_SHOW_MESSAGEBOX=1` 可手动弹窗。
macOS 可能向 stderr 打印 Connection Invalid 噪音，不影响 PASS。

## button-command

- 状态：`local`
- 命令：`python3 examples/button_command.py`
- 退出码：0
- 完整输出：`reports/logs/button_command.log`

```text
clicked=['ok']
PASS
```

## canvas-draw

- 状态：`local`
- 命令：`python3 examples/canvas_draw.py`
- 退出码：0
- 完整输出：`reports/logs/canvas_draw.log`

```text
types={1: 'rectangle', 2: 'text'}
PASS
```

## entry-get-set

- 状态：`local`
- 命令：`python3 examples/entry_get_set.py`
- 退出码：0
- 完整输出：`reports/logs/entry_get_set.log`

```text
first='你好' second='世界'
PASS
```

## grid-pack-geometry

- 状态：`local`
- 命令：`python3 examples/grid_pack_geometry.py`
- 退出码：0
- 完整输出：`reports/logs/grid_pack_geometry.log`

```text
grid_a={'in': <tkinter.Frame object .!frame>, 'column': '0', 'row': '0', 'columnspan': '1', 'rowspan': '1', 'ipadx': '0', 'ipady': '0', 'padx': '0', 'pady': '0', 'sticky': ''} pack_footer={'in': <tkinter.Tk object .>, 'anchor': 'center', 'expand': '0', 'fill': 'none', 'ipadx': '0', 'ipady': '0', 'padx': '0', 'pady': '0', 'side': 'bottom'}
PASS
```

## listbox-select

- 状态：`local`
- 命令：`python3 examples/listbox_select.py`
- 退出码：0
- 完整输出：`reports/logs/listbox_select.log`

```text
idxs=(1,) text='香蕉'
PASS
```

## menu-basic

- 状态：`local`
- 命令：`python3 examples/menu_basic.py`
- 退出码：0
- 完整输出：`reports/logs/menu_basic.log`

```text
called=['new']
PASS
```

## messagebox-info

- 状态：`local`
- 命令：`python3 examples/messagebox_info.py`
- 退出码：0
- 完整输出：`reports/logs/messagebox_info.log`

```text
mode=api-only-skip-modal showinfo_return_doc=ok
PASS
```

## stringvar-trace

- 状态：`local`
- 命令：`python3 examples/stringvar_trace.py`
- 退出码：0
- 完整输出：`reports/logs/stringvar_trace.log`

```text
events=['alpha', 'beta']
PASS
```

## toplevel-window

- 状态：`local`
- 命令：`python3 examples/toplevel_window.py`
- 退出码：0
- 完整输出：`reports/logs/toplevel_window.log`

```text
title='详情' toplevels=1
PASS
```

## ttk-treeview

- 状态：`local`
- 命令：`python3 examples/ttk_treeview.py`
- 退出码：0
- 完整输出：`reports/logs/ttk_treeview.log`

```text
sel=('I001',) values=('42KB',)
PASS
```

