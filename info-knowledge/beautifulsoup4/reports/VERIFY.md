# VERIFY：beautifulsoup4 Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=9, formal=0, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| css-select-find | local | 0 |
| extract-links-attrs | local | 0 |
| get-text-separator | local | 0 |
| modify-decompose | local | 0 |
| navigate-tree | local | 0 |
| parse-html-basic | local | 0 |
| parse-xml-lxml | local | 0 |
| prettify-output | local | 0 |
| soupstrainer-filter | local | 0 |

## css-select-find

- 状态：`local`
- 命令：`python3 examples/css_select_find.py`
- 退出码：0
- 完整输出：`reports/logs/css_select_find.log`

```text
titles=['Alpha', 'Beta']
PASS
```

## extract-links-attrs

- 状态：`local`
- 命令：`python3 examples/extract_links_attrs.py`
- 退出码：0
- 完整输出：`reports/logs/extract_links_attrs.log`

```text
links=[{'text': '文档', 'href': '/docs'}, {'text': '外链', 'href': 'https://example.com'}]
PASS
```

## get-text-separator

- 状态：`local`
- 命令：`python3 examples/get_text_separator.py`
- 退出码：0
- 完整输出：`reports/logs/get_text_separator.log`

```text
text=第一段|第二段
PASS
```

## modify-decompose

- 状态：`local`
- 命令：`python3 examples/modify_decompose.py`
- 退出码：0
- 完整输出：`reports/logs/modify_decompose.log`

```text
clean=<div id="main"><p>已清洗</p></div>
PASS
```

## navigate-tree

- 状态：`local`
- 命令：`python3 examples/navigate_tree.py`
- 退出码：0
- 完整输出：`reports/logs/navigate_tree.log`

```text
parent=ul
next=B
children=['A']
PASS
```

## parse-html-basic

- 状态：`local`
- 命令：`python3 examples/parse_html_basic.py`
- 退出码：0
- 完整输出：`reports/logs/parse_html_basic.log`

```text
title=示例页
body=你好，世界
PASS
```

## parse-xml-lxml

- 状态：`local`
- 命令：`python3 examples/parse_xml_lxml.py`
- 退出码：0
- 完整输出：`reports/logs/parse_xml_lxml.log`

```text
items=['一', '二']
PASS
```

## prettify-output

- 状态：`local`
- 命令：`python3 examples/prettify_output.py`
- 退出码：0
- 完整输出：`reports/logs/prettify_output.log`

```text
lines=8
has_div=True
PASS
```

## soupstrainer-filter

- 状态：`local`
- 命令：`python3 examples/soupstrainer_filter.py`
- 退出码：0
- 完整输出：`reports/logs/soupstrainer_filter.log`

```text
text=正文
has_nav=False
PASS
```
