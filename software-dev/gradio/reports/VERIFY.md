# VERIFY：gradio Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：gradio 6.30.0 + pandas；验证：构造组件 / 直接调 fn / launch 冒烟
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 说明：全部标记为 `local`（本机实跑有意义断言）；未做浏览器目视回归。

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| blocks-textbox-button | local | 0 |
| chat-interface-light | local | 0 |
| dataframe-filter | local | 0 |
| examples-preset | local | 0 |
| file-input-bytes | local | 0 |
| interface-echo | local | 0 |
| launch-smoke | local | 0 |
| theme-soft | local | 0 |
| update-components | local | 0 |

## blocks-textbox-button

- 状态：`local`
- 方法：构造 Blocks + 调 to_upper
- 命令：`python3 examples/blocks_textbox_button.py`
- 退出码：0
- 完整输出：`reports/logs/blocks_textbox_button.log`

```text
HI
fns 1
PASS
```

## chat-interface-light

- 状态：`local`
- 方法：构造 ChatInterface + 调 reply
- 命令：`python3 examples/chat_interface_light.py`
- 退出码：0
- 完整输出：`reports/logs/chat_interface_light.log`

```text
收到：ping
ChatInterface
PASS

  warnings.warn(
  warnings.warn(
  warnings.warn(
  warnings.warn(
```

## dataframe-filter

- 状态：`local`
- 方法：过滤逻辑断言
- 命令：`python3 examples/dataframe_filter.py`
- 退出码：0
- 完整输出：`reports/logs/dataframe_filter.log`

```text
[{'城市': '北京', '销量': 10}, {'城市': '北京', '销量': 15}]
PASS
```

## examples-preset

- 状态：`local`
- 方法：Interface examples + greet
- 命令：`python3 examples/examples_preset.py`
- 退出码：0
- 完整输出：`reports/logs/examples_preset.log`

```text
你好，世界
examples True
PASS
```

## file-input-bytes

- 状态：`local`
- 方法：读 fixtures 字节数
- 命令：`python3 examples/file_input_bytes.py`
- 退出码：0
- 完整输出：`reports/logs/file_input_bytes.log`

```text
bytes=13
PASS
```

## interface-echo

- 状态：`local`
- 方法：Interface + echo
- 命令：`python3 examples/interface_echo.py`
- 退出码：0
- 完整输出：`reports/logs/interface_echo.log`

```text
你说：你好
Interface
PASS
```

## launch-smoke

- 状态：`local`
- 方法：prevent_thread_lock launch + close
- 命令：`python3 examples/launch_smoke.py`
- 退出码：0
- 完整输出：`reports/logs/launch_smoke.log`

```text
url http://127.0.0.1:7861/
Closing server running on port: 7861
PASS
```

## theme-soft

- 状态：`local`
- 方法：themes.Soft + Blocks
- 命令：`python3 examples/theme_soft.py`
- 退出码：0
- 完整输出：`reports/logs/theme_soft.log`

```text
Soft
PASS

  with gr.Blocks(theme=theme) as demo:
```

## update-components

- 状态：`local`
- 方法：gr.update 字典断言
- 命令：`python3 examples/update_components.py`
- 退出码：0
- 完整输出：`reports/logs/update_components.log`

```text
3 {'value': '计数=3', '__type__': 'update'}
PASS
```

