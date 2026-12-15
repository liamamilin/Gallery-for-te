# VERIFY：jinja2 Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：jinja2（requirements.txt）
- 网络：案例不访问外网（build 隔离构建可能使用本地已缓存 wheel）
- 批量：`python3 scripts/verify_examples.py` → **12/12 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| autoescape-html | local | 0 |
| custom-filter | local | 0 |
| environment-filesystem-loader | local | 0 |
| extends-block | local | 0 |
| filters-pipeline | local | 0 |
| include-partial | local | 0 |
| loop-for | local | 0 |
| macro-call | local | 0 |
| strict-undefined | local | 0 |
| template-from-string | local | 0 |
| tests-if | local | 0 |
| tojson-filter | local | 0 |

## autoescape-html

- 状态：`local`
- 命令：`python3 examples/autoescape_html.py`
- 退出码：0
- 完整输出：`reports/logs/autoescape_html.log`

```text
&lt;script&gt;x&lt;/script&gt;
PASS
```

## custom-filter

- 状态：`local`
- 命令：`python3 examples/custom_filter.py`
- 退出码：0
- 完整输出：`reports/logs/custom_filter.log`

```text
hello-world
PASS
```

## environment-filesystem-loader

- 状态：`local`
- 命令：`python3 examples/environment_filesystem_loader.py`
- 退出码：0
- 完整输出：`reports/logs/environment_filesystem_loader.log`

```text
Hello, Linus!
PASS
```

## extends-block

- 状态：`local`
- 命令：`python3 examples/extends_block.py`
- 退出码：0
- 完整输出：`reports/logs/extends_block.log`

```text
TITLE:仪表盘 BODY:欢迎
PASS
```

## filters-pipeline

- 状态：`local`
- 命令：`python3 examples/filters_pipeline.py`
- 退出码：0
- 完整输出：`reports/logs/filters_pipeline.log`

```text
A|B|C / fallback
PASS
```

## include-partial

- 状态：`local`
- 命令：`python3 examples/include_partial.py`
- 退出码：0
- 完整输出：`reports/logs/include_partial.log`

```text
HEADER:站点 BODY:正文
PASS
```

## loop-for

- 状态：`local`
- 命令：`python3 examples/loop_for.py`
- 退出码：0
- 完整输出：`reports/logs/loop_for.log`

```text
1:alpha
2:beta
PASS
```

## macro-call

- 状态：`local`
- 命令：`python3 examples/macro_call.py`
- 退出码：0
- 完整输出：`reports/logs/macro_call.log`

```text
<button class="primary">保存</button>
PASS
```

## strict-undefined

- 状态：`local`
- 命令：`python3 examples/strict_undefined.py`
- 退出码：0
- 完整输出：`reports/logs/strict_undefined.log`

```text
ok raised
PASS
```

## template-from-string

- 状态：`local`
- 命令：`python3 examples/template_from_string.py`
- 退出码：0
- 完整输出：`reports/logs/template_from_string.log`

```text
你好，Ada
PASS
```

## tests-if

- 状态：`local`
- 命令：`python3 examples/tests_if.py`
- 退出码：0
- 完整输出：`reports/logs/tests_if.log`

```text
ready even
PASS
```

## tojson-filter

- 状态：`local`
- 命令：`python3 examples/tojson_filter.py`
- 退出码：0
- 完整输出：`reports/logs/tojson_filter.log`

```text
{"n": 1, "ok": true}
PASS
```
