# VERIFY：feedparser Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, formal=0, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| bozo-malformed | local | 0 |
| content-encoded | local | 0 |
| date-parsed | local | 0 |
| entry-title-link | local | 0 |
| feed-metadata | local | 0 |
| iterate-entries | local | 0 |
| parse-atom-string | local | 0 |
| parse-rss-string | local | 0 |

## bozo-malformed

- 状态：`local`
- 命令：`python3 examples/bozo_malformed.py`
- 退出码：0
- 完整输出：`reports/logs/bozo_malformed.log`

```text
bozo=True
exc_type=SAXParseException
PASS
```

## content-encoded

- 状态：`local`
- 命令：`python3 examples/content_encoded.py`
- 退出码：0
- 完整输出：`reports/logs/content_encoded.log`

```text
html=<p>正文<b>粗体</b></p>
PASS
```

## date-parsed

- 状态：`local`
- 命令：`python3 examples/date_parsed.py`
- 退出码：0
- 完整输出：`reports/logs/date_parsed.log`

```text
year=2024 month=1
PASS
```

## entry-title-link

- 状态：`local`
- 命令：`python3 examples/entry_title_link.py`
- 退出码：0
- 完整输出：`reports/logs/entry_title_link.log`

```text
items=[{'title': 'T', 'link': 'https://example.com/t', 'summary': 'S'}]
PASS
```

## feed-metadata

- 状态：`local`
- 命令：`python3 examples/feed_metadata.py`
- 退出码：0
- 完整输出：`reports/logs/feed_metadata.log`

```text
feed={'title': '元数据源', 'link': 'https://example.com/', 'description': '说明'}
PASS
```

## iterate-entries

- 状态：`local`
- 命令：`python3 examples/iterate_entries.py`
- 退出码：0
- 完整输出：`reports/logs/iterate_entries.log`

```text
hit=['产品发布']
PASS
```

## parse-atom-string

- 状态：`local`
- 命令：`python3 examples/parse_atom_string.py`
- 退出码：0
- 完整输出：`reports/logs/parse_atom_string.log`

```text
title=Atom源
entry=Hello
PASS
```

## parse-rss-string

- 状态：`local`
- 命令：`python3 examples/parse_rss_string.py`
- 退出码：0
- 完整输出：`reports/logs/parse_rss_string.log`

```text
title=示例源
n=1 bozo=False
PASS
```
